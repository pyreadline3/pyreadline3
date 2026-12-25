"""Text with a NUL character, which can come from a paste or a program."""

from .conftest import Start


def test_a_nul_character_in_inserted_text_is_dropped(start: Start) -> None:
    session = start(
        "import readline\n"
        'readline.set_pre_input_hook(lambda: readline.insert_text("a\\0b"))\n'
        'line = input("ready> ")\n'
        'print("got", ascii(line))\n'
    )
    session.wait_for("ready> ab")
    session.press("c\r")
    session.wait_for("got 'abc'")
