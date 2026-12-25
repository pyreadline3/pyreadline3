# *****************************************************************************
#     Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#     Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

import re
from typing import Any

from .api import get_clipboard_text

__all__ = ["get_clipboard_text_and_convert"]


def _make_num(x: Any) -> Any:
    try:
        return int(x)
    except ValueError:
        try:
            return float(x)
        except ValueError:
            try:
                return complex(x)
            except ValueError:
                return x


def _make_list_of_list(txt: str) -> tuple[
    list[list[Any]],
    bool,
]:

    ut = []
    flag = False

    for line in [x for x in re.split("\r?\n", txt) if x != ""]:
        words = [_make_num(x) for x in line.split("\t")]

        if str in list(map(type, words)):
            flag = True

        ut.append(words)

    return (
        ut,
        flag,
    )


def get_clipboard_text_and_convert(paste_list: bool = False) -> str:
    """Get txt from clipboard. if paste_list==True the convert tab separated
    data to list of lists. Enclose list of list in array() if all elements are
    numeric"""

    txt = get_clipboard_text()

    if not txt:
        return ""

    if not paste_list:
        return txt

    if "\t" not in txt:
        return txt

    array, flag = _make_list_of_list(txt)

    # As repr, but without spaces between the elements.
    rows = ["[%s]" % ",".join(map(repr, row)) for row in array]
    txt = "[%s]" % ",".join(rows)

    if not flag:
        txt = "array(%s)" % txt

    return txt
