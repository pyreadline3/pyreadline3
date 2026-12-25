# *****************************************************************************
#       Copyright (C) 2003-2006 Gary Bishop.
#       Copyright (C) 2006-2020 Michael Graz. <mgraz@plan10.com>
#       Copyright (C) 2006-2020 Jorgen Stenarson. <jorgen.stenarson@bostream.nu>
#       Copyright (C) 2020 Bassem Girgis. <brgirgis@gmail.com>
#
#  Distributed under the terms of the BSD License.  The full license is in
#  the file COPYING, distributed as part of this software.
# *****************************************************************************

from __future__ import annotations

import string
import typing

from ..logger import log
from .vi_list import ViList as _ViList

if typing.TYPE_CHECKING:
    from .._types import Sequence

    _Line = Sequence[str]

__all__: list[str] = []


def vi_is_word(char: str) -> bool:
    log("xx vi_is_word: type(%s), %s" % (type(char), char))
    return char.isalpha() or char.isdigit() or char == "_"


def vi_is_space(char: str) -> bool:
    return char.isspace()


def vi_is_word_or_space(char: str) -> bool:
    return vi_is_word(char) or vi_is_space(char)


def vi_pos_word_short(line: _Line, index: int = 0, count: int = 1) -> int:
    try:
        for i in range(count):
            in_word = vi_is_word(line[index])
            if not in_word:
                while not vi_is_word(line[index]):
                    index += 1
            else:
                while vi_is_word(line[index]):
                    index += 1
            while vi_is_space(line[index]):
                index += 1
        return index
    except IndexError:
        return len(line)


def vi_pos_word_long(line: _Line, index: int = 0, count: int = 1) -> int:
    try:
        for i in range(count):
            in_space = vi_is_space(line[index])
            if not in_space:
                while not vi_is_space(line[index]):
                    index += 1
            while vi_is_space(line[index]):
                index += 1
        return index
    except IndexError:
        return len(line)


def vi_pos_end_short(line: _Line, index: int = 0, count: int = 1) -> int:
    try:
        for i in range(count):
            index += 1
            while vi_is_space(line[index]):
                index += 1
            in_word = vi_is_word(line[index])
            if not in_word:
                while not vi_is_word_or_space(line[index]):
                    index += 1
            else:
                while vi_is_word(line[index]):
                    index += 1
        return index - 1
    except IndexError:
        return max(0, len(line) - 1)


def vi_pos_end_long(line: _Line, index: int = 0, count: int = 1) -> int:
    try:
        for i in range(count):
            index += 1
            while vi_is_space(line[index]):
                index += 1
            while not vi_is_space(line[index]):
                index += 1
        return index - 1
    except IndexError:
        return max(0, len(line) - 1)


def vi_pos_back_short(line: _Line, index: int = 0, count: int = 1) -> int:
    line = _ViList(line)
    try:
        for i in range(count):
            index -= 1
            while vi_is_space(line[index]):
                index -= 1
            in_word = vi_is_word(line[index])
            if in_word:
                while vi_is_word(line[index]):
                    index -= 1
            else:
                while not vi_is_word_or_space(line[index]):
                    index -= 1
        return index + 1
    except IndexError:
        return 0


def vi_pos_back_long(line: _Line, index: int = 0, count: int = 1) -> int:
    line = _ViList(line)
    try:
        for i in range(count):
            index -= 1
            while vi_is_space(line[index]):
                index -= 1
            while not vi_is_space(line[index]):
                index -= 1
        return index + 1
    except IndexError:
        return 0


def vi_pos_erase_word(line: _Line, index: int) -> int:
    """Return where Ctrl+W deletes from: a word, or the spaces and signs before."""

    def is_boundary(position: int) -> bool:
        return vi_is_space(line[position]) or line[position] in string.punctuation

    if index == len(line):
        while index > 0 and vi_is_space(line[index - 1]):
            index -= 1
    boundary = index > 0 and is_boundary(index - 1)
    while index > 0 and is_boundary(index - 1) == boundary:
        index -= 1
    return index


def vi_pos_find_char_forward(
    line: _Line, char: str, index: int = 0, count: int = 1
) -> int:
    try:
        for i in range(count):
            index += 1
            while line[index] != char:
                index += 1
        return index
    except IndexError:
        return -1


def vi_pos_find_char_backward(
    line: _Line, char: str, index: int = 0, count: int = 1
) -> int:
    try:
        for i in range(count):
            index -= 1
            while True:
                if index < 0:
                    return -1
                if line[index] == char:
                    break
                index -= 1
        return index
    except IndexError:
        return -1


def vi_pos_to_char_forward(
    line: _Line, char: str, index: int = 0, count: int = 1
) -> int:
    index = vi_pos_find_char_forward(line, char, index, count)
    if index > 0:
        return index - 1
    return index


def vi_pos_to_char_backward(
    line: _Line, char: str, index: int = 0, count: int = 1
) -> int:
    index = vi_pos_find_char_backward(line, char, index, count)
    if index >= 0:
        return index + 1
    return index


_vi_dct_matching = {
    "<": (">", +1),
    ">": ("<", -1),
    "(": (")", +1),
    ")": ("(", -1),
    "[": ("]", +1),
    "]": ("[", -1),
    "{": ("}", +1),
    "}": ("{", -1),
}


def vi_pos_matching(line: _Line, index: int = 0) -> int:
    """Find matching <([{}])>"""
    anchor = None
    target = None
    delta = 1
    count = 0
    try:
        while True:
            if anchor is None:
                # first find anchor
                try:
                    target, delta = _vi_dct_matching[line[index]]
                    anchor = line[index]
                    count = 1
                except KeyError:
                    index += 1
                    continue
            else:
                # The anchor has been found, look for the corresponding target
                if index < 0:
                    return -1
                if line[index] == anchor:
                    count += 1
                elif line[index] == target:
                    count -= 1
                    if count == 0:
                        return index
            index += delta
    except IndexError:
        return -1
