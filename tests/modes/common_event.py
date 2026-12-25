"""A key event, and the key information of a key description."""

from pyreadline3.keysyms import make_key_press_from_key_description


class Event:
    def __init__(self, char):
        if char == "escape":
            self.char = "\x1b"
        elif char == "backspace":
            self.char = "\x08"
        elif char == "tab":
            self.char = "\t"
        elif char == "space":
            self.char = " "
        else:
            self.char = char


def keytext_to_keyinfo_and_event(keytext):
    keyinfo = make_key_press_from_key_description(keytext)
    if len(keytext) == 3 and keytext[0] == '"' and keytext[2] == '"':
        event = Event(keytext[1])
    else:
        event = Event(keyinfo.tuple()[3])
    return keyinfo, event
