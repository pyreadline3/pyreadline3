#!/usr/bin/env python3
"""Report a failed daily run of the tests as an issue.

The first failure opens an issue, and the next ones comment on it until it
is closed, so that a problem which lasts gives one issue::

    python .github/scripts/report_failed_tests.py https://github.com/.../runs/1

It needs the standard library and the ``gh`` command, which reads the
repository from ``GH_REPO`` and its token from ``GH_TOKEN``.
"""

import argparse
import json
import subprocess
import sys
from typing import Optional

#: Title of the issue, by which an open one is found again.
TITLE = "The daily tests fail"


def gh(*arguments: str) -> str:
    """Run the ``gh`` command and return what it prints.

    :param arguments: the arguments of the command
    :returns: the output
    :raises CalledProcessError: if the command fails
    """
    return subprocess.run(
        ["gh", *arguments], check=True, text=True, stdout=subprocess.PIPE
    ).stdout


def open_issue() -> Optional[int]:
    """Return the number of the open issue about the tests, if there is one."""
    listed = gh(
        "issue", "list", "--state", "open", "--author", "app/github-actions",
        "--limit", "100", "--json", "number,title",
    )  # fmt: skip
    numbers = [i["number"] for i in json.loads(listed) if i["title"] == TITLE]
    return min(numbers, default=None)


def main() -> int:
    """Open the issue or comment on it, and return the exit status."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("url", help="the address of the failed run")
    url = parser.parse_args().url

    body = f"The daily run of the tests on `master` failed: {url}"
    try:
        number = open_issue()
        if number is None:
            print(gh("issue", "create", "--title", TITLE, "--body", body).strip())
        else:
            print(gh("issue", "comment", str(number), "--body", body).strip())
    except subprocess.CalledProcessError as error:
        # gh has printed the reason.
        print("error: the failure was not reported.", file=sys.stderr)
        return error.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
