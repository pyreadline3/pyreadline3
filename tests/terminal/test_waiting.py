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
