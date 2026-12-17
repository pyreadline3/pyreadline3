# Contributing to pyreadline3

Bug reports, feature requests and pull requests are welcome. The package works on Windows only, so you need Windows to run its tests.

## Asking a question

Ask in the [discussions](https://github.com/pyreadline3/pyreadline3/discussions), also when you are not sure that something is a bug.

## Reporting a problem

Open an issue at https://github.com/pyreadline3/pyreadline3/issues. The form asks for:

- the versions of `pyreadline3`, Python and Windows
- the terminal: Windows Terminal, conhost, the VS Code terminal and so on
- the program which shows the problem
- the steps to reproduce it
- whether the environment variable `PYTHON_BASIC_REPL` is set

Report a vulnerability privately instead, as [SECURITY.md](SECURITY.md) describes.

## Making a change

You need [uv](https://docs.astral.sh/uv/) and `make`.

```shell
git clone https://github.com/pyreadline3/pyreadline3.git
cd pyreadline3
make install   # create the environment with uv
make check     # lint, type check, test and build the docs
```

Run `make` to list all targets, and `make test-all` to run the tests on every supported Python version. A pull request should:

- keep `make check` passing
- add tests for the change; a fix comes with a test which fails without it
- test console behavior in a real pseudo console, in `tests/terminal`
- keep `readline` behaving as in the [Python documentation](https://docs.python.org/3/library/readline.html)
- keep the names which other projects import from the package
- update the documentation in the same pull request, with an "Unreleased" entry in `docs/project/changelog.rst`
- put every new class in its own module, and keep every file under 300 lines; `tests/test_repository_rules.py` checks both

The version of a release is the git tag: `v3.5.6` gives `3.5.6`. The maintainer makes releases, as `docs/project/development.rst` describes.
