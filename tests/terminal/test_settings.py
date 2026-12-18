"""The settings file ``pyreadlineconfig.ini`` in the home folder."""

from pathlib import Path

from .conftest import Start


def test_the_prompt_and_the_input_have_the_colors_of_the_settings(
    start: Start, tmp_path: Path
) -> None:
    (tmp_path / "pyreadlineconfig.ini").write_text(
        'set_prompt_color("red")\nset_input_color("green")\n', encoding="utf-8"
    )
    session = start('import readline\ninput("ready> ")\n')
    session.wait_for("ready> ")
    session.press("abc")
    session.wait_for("ready> abc")
    assert session.color(0, 0) in ("brightred", "ff0000")
    assert session.color(7, 0) in ("brightgreen", "00ff00")


def test_an_error_in_the_settings_is_reported_and_readline_still_works(
    start: Start, tmp_path: Path
) -> None:
    settings = tmp_path / "pyreadlineconfig.ini"
    settings.write_text(
        'set_prompt_color("red")\nno_such_function()\n', encoding="utf-8"
    )
    session = start('import readline\ninput("ready> ")\nprint("done")\n')
    session.wait_for("ready> ")
    # The message can wrap anywhere, so compare without spaces.
    shown = "".join(session.scrollback + session.screen).replace(" ", "")
    error = f"{settings}: line 2: NameError: name 'no_such_function' is not defined"
    assert shown.count(error.replace(" ", "")) == 1
    prompt_line = next(i for i, x in enumerate(session.screen) if "ready>" in x)
    assert session.color(0, prompt_line) in ("brightred", "ff0000")
    session.press("abcd\x1b[D\x1b[DX\r")
    session.wait_for("ready> abXcd")
    session.wait_for("done")
