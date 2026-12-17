"""A Windows pseudo console, driven with ctypes.

Windows Terminal and Visual Studio Code run their programs in a pseudo
console. Using one here lets a test press keys and read the screen of a real
Python process, without a window and without another dependency.
"""

import ctypes
import subprocess
import threading
from ctypes import wintypes
from typing import Dict, List, Optional

EXTENDED_STARTUPINFO_PRESENT = 0x00080000
CREATE_UNICODE_ENVIRONMENT = 0x00000400
STARTF_USESTDHANDLES = 0x00000100
PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE = 0x00020016
WAIT_OBJECT_0 = 0

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

STARTUPINFOW = type(
    "STARTUPINFOW",
    (ctypes.Structure,),
    {
        "_fields_": [
            ("cb", wintypes.DWORD),
            ("lpReserved", wintypes.LPWSTR),
            ("lpDesktop", wintypes.LPWSTR),
            ("lpTitle", wintypes.LPWSTR),
            ("dwX", wintypes.DWORD),
            ("dwY", wintypes.DWORD),
            ("dwXSize", wintypes.DWORD),
            ("dwYSize", wintypes.DWORD),
            ("dwXCountChars", wintypes.DWORD),
            ("dwYCountChars", wintypes.DWORD),
            ("dwFillAttribute", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("wShowWindow", wintypes.WORD),
            ("cbReserved2", wintypes.WORD),
            ("lpReserved2", ctypes.c_void_p),
            ("hStdInput", wintypes.HANDLE),
            ("hStdOutput", wintypes.HANDLE),
            ("hStdError", wintypes.HANDLE),
        ]
    },
)
STARTUPINFOEXW = type(
    "STARTUPINFOEXW",
    (ctypes.Structure,),
    {"_fields_": [("StartupInfo", STARTUPINFOW), ("lpAttributeList", ctypes.c_void_p)]},
)
PROCESS_INFORMATION = type(
    "PROCESS_INFORMATION",
    (ctypes.Structure,),
    {
        "_fields_": [
            ("hProcess", wintypes.HANDLE),
            ("hThread", wintypes.HANDLE),
            ("dwProcessId", wintypes.DWORD),
            ("dwThreadId", wintypes.DWORD),
        ]
    },
)

_HANDLE_P = ctypes.POINTER(wintypes.HANDLE)
_DWORD_P = ctypes.POINTER(wintypes.DWORD)
_SIZE_P = ctypes.POINTER(ctypes.c_size_t)

kernel32.SetConsoleCtrlHandler.argtypes = [ctypes.c_void_p, wintypes.BOOL]
kernel32.CreatePipe.argtypes = [_HANDLE_P, _HANDLE_P, ctypes.c_void_p, wintypes.DWORD]
kernel32.CreatePseudoConsole.argtypes = [
    wintypes._COORD,
    wintypes.HANDLE,
    wintypes.HANDLE,
    wintypes.DWORD,
    _HANDLE_P,
]
kernel32.CreatePseudoConsole.restype = ctypes.c_long
kernel32.ClosePseudoConsole.argtypes = [wintypes.HANDLE]
kernel32.ClosePseudoConsole.restype = None
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.InitializeProcThreadAttributeList.argtypes = [
    ctypes.c_void_p,
    wintypes.DWORD,
    wintypes.DWORD,
    _SIZE_P,
]
kernel32.UpdateProcThreadAttribute.argtypes = [
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.c_size_t,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.c_void_p,
    ctypes.c_void_p,
]
kernel32.DeleteProcThreadAttributeList.argtypes = [ctypes.c_void_p]
kernel32.DeleteProcThreadAttributeList.restype = None
kernel32.CreateProcessW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.LPWSTR,
    ctypes.c_void_p,
    ctypes.c_void_p,
    wintypes.BOOL,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.LPCWSTR,
    ctypes.c_void_p,
    ctypes.c_void_p,
]
kernel32.ReadFile.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    wintypes.DWORD,
    _DWORD_P,
    ctypes.c_void_p,
]
kernel32.WriteFile.argtypes = kernel32.ReadFile.argtypes
kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, _DWORD_P]


def _check(result: int) -> None:
    if not result:
        raise ctypes.WinError(ctypes.get_last_error())


class PseudoConsole:
    """A program running in a pseudo console of a given size."""

    def __init__(
        self,
        command: List[str],
        columns: int,
        lines: int,
        env: Dict[str, str],
        cwd: str,
    ) -> None:
        self._received: List[bytes] = []
        self._lock = threading.Lock()
        self._closed = False

        child_in, self._input = wintypes.HANDLE(), wintypes.HANDLE()
        self._output, child_out = wintypes.HANDLE(), wintypes.HANDLE()
        _check(
            kernel32.CreatePipe(
                ctypes.byref(child_in), ctypes.byref(self._input), None, 0
            )
        )
        _check(
            kernel32.CreatePipe(
                ctypes.byref(self._output), ctypes.byref(child_out), None, 0
            )
        )

        self._console = wintypes.HANDLE()
        status = kernel32.CreatePseudoConsole(
            wintypes._COORD(columns, lines),
            child_in,
            child_out,
            0,
            ctypes.byref(self._console),
        )
        if status != 0:
            raise ctypes.WinError(status)
        # The console has its own copies of these ends.
        kernel32.CloseHandle(child_in)
        kernel32.CloseHandle(child_out)

        self._process = self._start(command, env, cwd)
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()

    def _start(
        self, command: List[str], env: Dict[str, str], cwd: str
    ) -> wintypes.HANDLE:
        size = ctypes.c_size_t()
        kernel32.InitializeProcThreadAttributeList(None, 1, 0, ctypes.byref(size))
        attributes = ctypes.create_string_buffer(size.value)
        _check(
            kernel32.InitializeProcThreadAttributeList(
                attributes, 1, 0, ctypes.byref(size)
            )
        )
        _check(
            kernel32.UpdateProcThreadAttribute(
                attributes,
                0,
                PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE,
                self._console,
                ctypes.sizeof(wintypes.HANDLE),
                None,
                None,
            )
        )
        startup = STARTUPINFOEXW()
        startup.StartupInfo.cb = ctypes.sizeof(startup)
        # Without this the program would inherit the redirected streams of the
        # test run instead of using the pseudo console.
        startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES
        startup.lpAttributeList = ctypes.cast(attributes, ctypes.c_void_p)

        block = (
            "".join(f"{name}={value}\0" for name, value in sorted(env.items())) + "\0"
        )
        process = PROCESS_INFORMATION()
        # A program inherits whether Ctrl+C is ignored, and some shells and
        # test runners start their programs that way.
        kernel32.SetConsoleCtrlHandler(None, False)
        _check(
            kernel32.CreateProcessW(
                None,
                ctypes.create_unicode_buffer(subprocess.list2cmdline(command)),
                None,
                None,
                False,
                EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT,
                ctypes.create_unicode_buffer(block, len(block)),
                cwd,
                ctypes.byref(startup),
                ctypes.byref(process),
            )
        )
        kernel32.CloseHandle(process.hThread)
        kernel32.DeleteProcThreadAttributeList(attributes)
        return wintypes.HANDLE(process.hProcess)

    def _read(self) -> None:
        buffer = ctypes.create_string_buffer(65536)
        count = wintypes.DWORD()
        while kernel32.ReadFile(
            self._output, buffer, len(buffer), ctypes.byref(count), None
        ):
            data = buffer.raw[: count.value]
            # Newer consoles ask what the terminal can do, and wait for it.
            if b"\x1b[c" in data:
                self.write(b"\x1b[?61c")
            with self._lock:
                self._received.append(data)

    def take_output(self) -> bytes:
        """Return what the program wrote since the last call."""
        with self._lock:
            data = b"".join(self._received)
            self._received.clear()
        return data

    def write(self, data: bytes) -> None:
        """Send the bytes a terminal sends for the keys a user presses."""
        count = wintypes.DWORD()
        _check(
            kernel32.WriteFile(self._input, data, len(data), ctypes.byref(count), None)
        )

    def wait(self, seconds: float) -> Optional[int]:
        """Return the exit status, or None if the program still runs."""
        result = kernel32.WaitForSingleObject(self._process, int(seconds * 1000))
        if result != WAIT_OBJECT_0:
            return None
        status = wintypes.DWORD()
        _check(kernel32.GetExitCodeProcess(self._process, ctypes.byref(status)))
        return status.value

    def close(self) -> None:
        """Stop the program if it still runs, and free the console."""
        if self._closed:
            return
        self._closed = True
        if self.wait(0) is None:
            kernel32.TerminateProcess(self._process, 1)
        kernel32.ClosePseudoConsole(self._console)
        self._reader.join(5)
        for handle in (self._input, self._output, self._process):
            kernel32.CloseHandle(handle)
