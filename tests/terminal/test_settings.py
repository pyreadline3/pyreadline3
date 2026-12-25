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
    [(prompt, red), (typed, green)] = session.colors(0, 10)
    assert (prompt, typed) == ("ready> ", "abc")
    # Windows versions name the colors differently.
    assert red in ("brightred", "ff0000")
    assert green in ("brightgreen", "00ff00")
