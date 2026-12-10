"""Still Water Part 1, re-cut in the v2 format (hook first, fast pacing, short end)."""
import sys
import stillwater as O
from serieskit import *
SLUG, TITLE, PAL, PART = "still_water_part1_v2", "Still Water", "night", "1/3"
LINES, QUESTION, CHOICES = O.LINES, O.QUESTION, O.CHOICES
NEXT = "TOP COMMENT DECIDES PART 2"
AMBIENCE = "water"
HOOK = ("Something just knocked. From under your raft. In the middle of the lake.",
        "SOMETHING JUST KNOCKED. FROM UNDER YOUR RAFT. IN THE MIDDLE OF THE LAKE.", 6, 1.5)


def _wrap(f):
    def g(c, tl, t, T):
        O.ls, O.SPAN, O.M = T.ls, T.span, T.M
        f(c, tl, t)
    return g


SCENES = {k: _wrap(f) for k, f in O.DRAW.items()}


def SFX(T):
    d = T.M["durs"]
    ev = [("splash", T.span[2][0] + 0.3 + 0.62 * i) for i in range(int((T.span[2][1] - T.span[2][0]) / 0.62))]
    ev += [("swell", T.ls(7) + d[7] * 0.55 - 0.6)]
    ev += [("knock", T.ls(13) - 0.1 + k) for k in (0.0, 0.32, 0.64)]
    ev += [("hum", T.ls(17) + d[17] * 0.55)]
    return ev


if __name__ == "__main__":
    smain(sys.modules[__name__])
