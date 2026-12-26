"""Searching the history with Ctrl+R, Ctrl+S and Alt+P."""

import pytest

from .conftest import Start

PROGRAM = (
    "import readline\n"
    "for entry in {history!r}:\n"
    "    readline.add_history(entry)\n"
    'line = input("ready> ")\n'
    'print("got", repr(line))\n'
)


@pytest.mark.parametrize("history", [["alpha", "beta", "gamma"], ["alpha", "xyz"]])
def test_ctrl_r_finds_the_first_history_entry(start: Start, history: list[str]) -> None:
    session = start(PROGRAM.format(history=history))
    session.wait_for("ready> ")
    session.press("\x12alp")
    session.wait_for("alpha")
    session.press("\r")
    session.wait_for("got 'alpha'")
    assert "Traceback" not in "\n".join(session.scrollback + session.screen)


@pytest.mark.parametrize(
    ("history", "keys", "expected"),
    [
        (["alpha one", "beta two", "alpha three"], "\x12alpha\x12", "alpha one"),
        (["beta two", "alpha three"], "\x12alpha\x12", "alpha three"),
        # Ctrl+S pauses the output of the console, and Ctrl+Q resumes it.
        (
            ["alpha one", "beta two", "alpha three"],
            "\x12alpha\x12\x13\x11",
            "alpha three",
        ),
        (["alpha one", "beta two"], "\x12alpha\x13\x11", "alpha one"),
    ],
)
def test_search_again_goes_to_the_next_match_or_stays(
    start: Start, history: list[str], keys: str, expected: str
) -> None:
    session = start(PROGRAM.format(history=history))
    session.wait_for("ready> ")
    session.press(keys + "\r")
    session.wait_for(f"got {expected!r}")


def test_ctrl_r_shows_the_reverse_search_prompt(start: Start) -> None:
    session = start(PROGRAM.format(history=["one", "two"]))
    session.wait_for("ready> ")
    session.press("\x12tw")
    session.wait_for("`tw': two")
    assert session.screen[0].startswith("reverse-i-search")
    session.press("\r")
    session.wait_for("got 'two'")


def test_alt_p_searches_without_a_traceback(start: Start) -> None:
    session = start(PROGRAM.format(history=["two", "one", "twin"]))
    session.wait_for("ready> ")
    session.press("\x1bptw")
    session.wait_for("ready> :tw")
    session.press("\r")
    session.wait_until(lambda: session.screen[0] == "ready> twin")
    session.press("\r")
    session.wait_for("got 'twin'")
    assert "Traceback" not in "\n".join(session.scrollback + session.screen)


def test_alt_p_with_an_empty_query_keeps_the_line(start: Start) -> None:
    session = start(PROGRAM.format(history=["one", "two"]))
    session.wait_for("ready> ")
    session.press("draft\x1bp")
    session.wait_for("ready> :")
    session.press("\r")
    session.wait_until(lambda: session.screen[0] == "ready> draft")
    session.press("\r")
    session.wait_for("got 'draft'")
    assert "Traceback" not in "\n".join(session.scrollback + session.screen)


def test_alt_p_with_an_empty_query_repeats_the_last_search(start: Start) -> None:
    session = start(PROGRAM.format(history=["two", "one", "twin"]))
    session.wait_for("ready> ")
    session.press("\x1bptw\r")
    session.wait_until(lambda: session.screen[0] == "ready> twin")
    session.press("\x1bp")
    session.wait_for("ready> :")
    session.press("\r")
    session.wait_until(lambda: session.screen[0] != "ready> :")
    session.press("\r")
    session.wait_for("got 'two'")


@pytest.mark.parametrize("keys", ["\x12zz\x7f\x7f", "\x1bpzz\r", "\x1bnzz\r"])
def test_a_search_without_a_match_keeps_the_line(start: Start, keys: str) -> None:
    session = start(PROGRAM.format(history=["one", "two"]))
    session.wait_for("ready> ")
    session.press("draft\x1b[H" + keys + "\r")
    session.wait_for("got 'draft'")


@pytest.mark.parametrize("keys", ["\x12a b", "\x1bpa b\r"])
def test_the_text_searched_for_can_have_a_space(start: Start, keys: str) -> None:
    session = start(PROGRAM.format(history=["a b", "ab"]))
    session.wait_for("ready> ")
    session.press(keys + "\r")
    session.wait_for("got 'a b'")


@pytest.mark.parametrize(
    ("keys", "expected"),
    [("\x1b", "alphax"), ("\x1b[D", "alphxa"), ("\x07", "draftx")],
    ids=["Escape", "Left", "Ctrl+G"],
)
def test_ctrl_r_can_be_left_to_edit_the_line(
    start: Start, keys: str, expected: str
) -> None:
    session = start(PROGRAM.format(history=["alpha", "beta"]))
    session.wait_for("ready> ")
    session.press("draft\x1b[H\x12lph")
    session.wait_for("`lph': alpha")
    session.press(keys)
    session.wait_until(lambda: session.screen[0].startswith("ready> "))
    session.press("\x1b[Fx" if expected == "draftx" else "x")
    session.press("\r")
    session.wait_for(f"got {expected!r}")
