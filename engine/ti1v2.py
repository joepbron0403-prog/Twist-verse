"""Thin Ice Part 1, re-cut in the v2 format."""
import sys
import thinice as O
from serieskit import *
SLUG, TITLE, PAL, PART = "thin_ice_part1_v2", "Thin Ice", "winter", "1/3"
LINES, QUESTION, CHOICES = O.LINES, O.QUESTION, O.CHOICES
NEXT = "TOP COMMENT DECIDES PART 2"
AMBIENCE = "wind"
HOOK = ("Every winter, this lake keeps one person. This year, it picked you.",
        "EVERY WINTER, THIS LAKE KEEPS ONE PERSON. THIS YEAR, IT PICKED YOU.", 5, 3.0)


def _wrap(f):
    def g(c, tl, t, T):
        O.ls, O.SPAN, O.M = T.ls, T.span, T.M
        f(c, tl, t)
    return g


SCENES = {k: _wrap(f) for k, f in O.DRAW.items()}


def SFX(T):
    d = T.M["durs"]
    return [("crack", T.ls(6) + 0.3), ("tug", T.ls(7) + d[7] * 0.5), ("crack", T.ls(8)), ("bubbles", T.ls(9) + 0.2),
            ("hum", T.ls(12)), ("crack", T.ls(15) + 0.2), ("swell", T.ls(15))]


if __name__ == "__main__":
    smain(sys.modules[__name__])
