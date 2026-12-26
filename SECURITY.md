# Security policy

`pyreadline3` gives Python on Windows the `readline` module. It reads the keys of the console, keeps a history of the lines you type, and runs a settings file of yours at start. It makes no network connections and has no dependencies.

Two behaviors are intended and documented, and are not vulnerabilities:

- **The settings file is executed as Python.** `pyreadlinerc.py` in your home folder, or the file which `PYREADLINERC` names, is code, and runs with your rights each time `readline` is imported. Whoever can write that file or set that variable can already run programs as you.
- **The history is stored in plain text.** Every line you enter at a prompt is saved, passwords typed at an ordinary prompt included. Programs should read secrets with `getpass`, which does not use the history. The file has the rights of your home folder and is not encrypted.

A vulnerability is, for example:

- a way to make the package run code which is not in a file of the user, or in the package
- a line which is written to the history, or to the clipboard, which the user did not enter or copy
- a read or write outside the files which the documentation names
- a crash or a hang which an input of another program can cause

## Supported versions

Fixes are released for the latest version on [PyPI](https://pypi.org/project/pyreadline3/) only. Upgrade to it before reporting.

## Reporting a vulnerability

Do not open a public issue. Report privately with [Report a vulnerability](https://github.com/pyreadline3/pyreadline3/security/advisories/new) on the Security tab of the repository, with:

- the versions of `pyreadline3`, Python and Windows
- the steps or a short piece of code which shows the problem
- what an attacker could do with it

You can expect an answer within a week. When a report is confirmed, the fix is released as a new version, and an advisory which credits you, if you wish, is published with it.

A problem which is not a vulnerability, such as a wrong key binding, is an ordinary bug: open an [issue](https://github.com/pyreadline3/pyreadline3/issues).
