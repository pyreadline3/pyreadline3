"""What the screen and the scrollback show around the prompt."""

from .conftest import Start

NUMBERS = """
import readline
for i in range(30):
    print("line%d" % i)
input("ready> ")
"""


def test_no_line_is_lost_when_the_prompt_is_at_the_bottom(start: Start) -> None:
    session = start(NUMBERS, lines=12)
    session.wait_for("ready> ")
    session.console.wait(0.5)
    shown = session.scrollback + session.screen
    assert [line for line in shown if line.startswith("line")] == [
        f"line{i}" for i in range(30)
    ]


def test_a_long_line_at_the_bottom_keeps_the_output_above(start: Start) -> None:
    session = start(NUMBERS, lines=12)
    session.wait_for("ready> ")
    session.press("x" * 200)
    # Each key redraws the line, which takes long on a busy machine.
    session.wait_until(lambda: "".join(session.screen).count("x") == 200, 60)
    shown = session.scrollback + session.screen
    assert [line for line in shown if line.startswith("line")] == [
        f"line{i}" for i in range(30)
    ]


def test_control_l_moves_the_prompt_and_the_line_to_the_top(start: Start) -> None:
    session = start(NUMBERS)
    session.wait_for("ready> ")
    session.press("abc")
    session.wait_for("ready> abc")
    session.press("\x0c")
    session.wait_until(lambda: session.screen[0] == "ready> abc")
    session.press("d")
    # The cursor moves after the text is drawn: wait for the whole state.
    session.wait_until(
        lambda: (
            session.screen[0] == "ready> abcd"
            and not any(session.screen[1:])
            and session.cursor == (11, 0)
        )
    )
