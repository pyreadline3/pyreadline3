"""What happens while the prompt waits for a key."""

from .conftest import Start

INTERRUPT = """
import readline
try:
    input("> ")
except KeyboardInterrupt:
    print("interrupted")
"""

HOOK = """
import ctypes, readline
calls = []
hook = ctypes.CFUNCTYPE(ctypes.c_int)(lambda: calls.append(1) or 0)
pointer = ctypes.c_void_p.in_dll(ctypes.pythonapi, "PyOS_InputHook")
pointer.value = ctypes.cast(hook, ctypes.c_void_p).value
input("> ")
pointer.value = None
print("often" if len(calls) >= 5 else "calls=%d" % len(calls))
"""

IDLE = """
import threading, time, readline
def measure():
    time.sleep(0.5)
    before = time.process_time()
    time.sleep(2)
    print("used=%.3f" % (time.process_time() - before))
threading.Thread(target=measure, daemon=True).start()
input("> ")
"""


def test_ctrl_c_interrupts_at_once(start: Start) -> None:
    session = start(INTERRUPT)
    session.wait_for("> ")
    session.console.wait(0.3)
    session.press("\x03")
    session.wait_for("interrupted")


def test_the_input_hook_runs_while_waiting(start: Start) -> None:
    # Event loops such as the one of tkinter depend on it.
    session = start(HOOK)
    session.wait_for("> ")
    session.console.wait(1)
    session.press("x\r")
    session.wait_for("often")


def test_waiting_for_a_key_uses_no_processor_time(start: Start) -> None:
    # Issue 47: the wait polled the console without a pause, a busy core.
    session = start(IDLE)
    session.wait_for("used=")
    line = next(line for line in session.screen if "used=" in line)
    used = float(line.split("used=")[1].split()[0])
    session.press("\r")
    assert used < 0.2, f"{used:.3f} s of processor time in 2 s of waiting"


EMPTY_INPUT = """
import subprocess, sys
code = "import readline\\ntry: input('? ')\\nexcept EOFError: print('end of file')"
try:
    subprocess.run([sys.executable, "-c", code], stdin=subprocess.DEVNULL, timeout=5)
except subprocess.TimeoutExpired:
    print("hangs")
"""


def test_input_from_nul_ends_at_once(start: Start) -> None:
    # The input is NUL, not a console, and the output is still the console.
    session = start(EMPTY_INPUT)
    session.wait_until(
        lambda: any(t in "".join(session.screen) for t in ("end of file", "hangs"))
    )
    assert "end of file" in "".join(session.screen)
