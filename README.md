<img src="https://raw.githubusercontent.com/pyreadline3/pyreadline3/master/docs/_static/logo.png" width="96" height="96" alt="The logo: two prompts which form a 3, and a cursor">

# pyreadline3

[![Tests](https://github.com/pyreadline3/pyreadline3/actions/workflows/tests.yml/badge.svg)](https://github.com/pyreadline3/pyreadline3/actions/workflows/tests.yml)
[![Documentation](https://readthedocs.org/projects/pyreadline3/badge/?version=latest)](https://pyreadline3.readthedocs.io/)
[![PyPI version](https://img.shields.io/pypi/v/pyreadline3)](https://pypi.org/project/pyreadline3/)
[![Python versions](https://img.shields.io/pypi/pyversions/pyreadline3)](https://pypi.org/project/pyreadline3/)
[![Weekly downloads](https://img.shields.io/pypi/dw/pyreadline3?label=downloads%2Fweek)](https://pypistats.org/packages/pyreadline3)
[![Monthly downloads](https://img.shields.io/pypi/dm/pyreadline3?label=downloads%2Fmonth)](https://pypistats.org/packages/pyreadline3)
[![Total downloads](https://img.shields.io/pepy/dt/pyreadline3?label=total%20downloads)](https://pepy.tech/projects/pyreadline3)
[![License](https://img.shields.io/pypi/l/pyreadline3)](https://github.com/pyreadline3/pyreadline3/blob/master/LICENSE.md)

The `readline` module for Python on Windows: line editing, history and tab completion at the console prompt. Written in Python on top of `ctypes`, with no dependencies.

CPython on Linux and macOS has a `readline` module, and CPython on Windows does not. `pyreadline3` installs one, so code which imports `readline` runs on Windows, and `input()`, `cmd` and `pdb` get the editing keys and the history people expect.

Full documentation: **https://pyreadline3.readthedocs.io/**

## Installation

```shell
pip install pyreadline3
```

If your own package needs it on Windows only, depend on it with an environment marker:

```text
pyreadline3; sys_platform == "win32"
```

## Example

After installation, `import readline` works and the prompt of `input()` is editable:

```python
import readline

WORDS = ["start", "status", "stop"]

def complete(text, state):
    matches = [word for word in WORDS if word.startswith(text)]
    return matches[state] if state < len(matches) else None

readline.set_completer(complete)
readline.parse_and_bind("tab: complete")
command = input("> ")  # arrow keys, Ctrl-R search, Tab completion
```

Type `st` and press Tab:

<img src="https://raw.githubusercontent.com/pyreadline3/pyreadline3/master/docs/_static/screenshot-completion.png" width="604" alt="The example in a terminal: after st and Tab, it lists start, status and stop, and the prompt shows st again">

The interactive prompt of Python, with Tab after `name.is` and colors from the settings file:

<img src="https://raw.githubusercontent.com/pyreadline3/pyreadline3/master/docs/_static/screenshot-prompt.png" width="604" alt="The Python prompt in green with yellow input: after name.is and Tab, it lists the methods of the text which start with is">

## Features

- The functions of CPython's `readline` module, apart from a few listed in the documentation
- Emacs (default) and Vi editing modes
- History, with incremental search, saved to and loaded from a file
- Tab completion through the completer function of your program
- Selection with the Shift keys, and copy and paste with the Windows clipboard
- Settings and key bindings in `~/pyreadlineconfig.ini`, which is executed as Python code
- Pure Python, with no dependencies

## Compatibility

- Windows, and Python 3.11 or newer. Importing it on another system raises a `RuntimeError`.
- Python 3.13 and newer have their own interactive prompt, which does not use `readline`. Set the environment variable `PYTHON_BASIC_REPL` to use `pyreadline3` at that prompt. `input()`, `pdb`, `cmd` and `code` still use it. See the [Python versions](https://pyreadline3.readthedocs.io/en/latest/guide/python-versions.html) page.

## Documentation

- [What it is and when you need it](https://pyreadline3.readthedocs.io/en/latest/guide/overview.html)
- [Key bindings](https://pyreadline3.readthedocs.io/en/latest/guide/key-bindings.html)
- [Configuration](https://pyreadline3.readthedocs.io/en/latest/guide/configuration.html)
- [History](https://pyreadline3.readthedocs.io/en/latest/guide/history.html)
- [Changelog](https://pyreadline3.readthedocs.io/en/latest/project/changelog.html)

## Contributing

Questions, bug reports and pull requests are welcome in the [issue tracker](https://github.com/pyreadline3/pyreadline3/issues). The [development guide](https://pyreadline3.readthedocs.io/en/latest/project/development.html) describes the setup, the tests and how a release is made.

## License

A BSD-type license; see [LICENSE.md](https://github.com/pyreadline3/pyreadline3/blob/master/LICENSE.md). The project is based on `pyreadline`, which in turn is based on a `ctypes` implementation by Gary Bishop.
