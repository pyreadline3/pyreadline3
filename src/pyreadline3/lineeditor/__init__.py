__all__ = ["end_of_line", "lineobj", "prev_char", "wordmatcher"]

# Not the interface, but star imports of this module gave them; 4.0 drops them.
_KEPT_FOR_STAR_IMPORT = [
    "current_word",
    "history",
    "line_positioner",
    "line_slice",
    "mark",
    "next_char",
    "next_word_end",
    "next_word_start",
    "point",
    "prev_space",
    "prev_word_end",
    "prev_word_start",
    "start_of_line",
    "word_end",
    "word_start",
]
__all__ += _KEPT_FOR_STAR_IMPORT
