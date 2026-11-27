import sys, math
from talekit import *

SLUG, TITLE, PAL = "t06_village", "The Drowned Village", "day"
LINES = [
    (0, "Before they built the dam, there was a village in this valley.", "BEFORE THEY BUILT THE DAM, THERE WAS A VILLAGE IN THIS VALLEY."),
    (0, "In 1962, they flooded it. Everyone was told to leave. Everyone did.", "IN 1962, THEY FLOODED IT. EVERYONE WAS TOLD TO LEAVE. EVERYONE DID."),
    (1, "Today you're diving over the old church. Fifty meters down.", "TODAY YOU'RE DIVING OVER THE OLD CHURCH. FIFTY METERS DOWN."),
    (1, "Fish swim through the windows. It's perfectly quiet.", "FISH SWIM THROUGH THE WINDOWS. IT'S PERFECTLY QUIET."),
    (2, "Then you hear it.", "THEN YOU HEAR IT."),
    (2, "The church bell. Ringing. Underwater.", "THE CHURCH BELL. RINGING. UNDERWATER."),
    (3, "And in every window, one by one, a candle lights up.", "AND IN EVERY WINDOW, ONE BY ONE, A CANDLE LIGHTS UP."),
    (3, "Someone never left.", "SOMEONE NEVER LEFT."),
    (3, "And now they've noticed you.", "AND NOW THEY'VE NOTICED YOU."),
]
QUESTION = "WOULD YOU SWIM CLOSER?"
WL = 420


def scene(c, tl, t, T, dive_y, cam_y, z, candles=0.0, ring=None, look=0.3, eyes="open", faces=0.0):
    cam = Cam(c); cam.fx, cam.fy = 540, 1200; cam.z = z; cam.y = cam_y + 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(820, 200, 60), floor=False, reeds=False, trees=True)
    cam.push(1.0)
    rect(c, -300, 900, W + 300, H + 1200, P(shader=lin(0, 900, 0, 2600, [(0, "#06304a", 0), (0.5, "#021624", 230), (1, "#010a12", 255)])))
    c.drawPath(smooth([(-300, 2380), (300, 2300), (800, 2340), (1400, 2290), (1400, 2900), (-300, 2900)], k=0.4), P("#04141f"))
    church(c, 520, 2330, 1.3, candles=candles, t=t)
    if faces > 0:
        for wx in (-150, -70, 10, 90):
            pale_face(c, 520 + wx * 1.3, 2330 - 205, 20, smile=True, a=230 * faces)
    if ring is not None:
        for i in range(3):
            a = (t - ring - i * 0.5)
            if 0 < a < 2.0:
                circle(c, 520 + 190 * 1.3, 2330 - 440 * 1.3, 60 + 500 * eio(a / 2.0), P("#bff6ff", 120 * (1 - a / 2.0), stroke=5))
    for i in range(6):
        x = (i * 190 + t * 40) % 1300 - 100
        c.save(); c.translate(x, 1900 + 40 * math.sin(t + i)); oval(c, 0, 0, 16, 6, P("#7fb8c8")); c.restore()
    diver(c, 600, dive_y, 50, t, look=look, eyes=eyes, tilt=30)
    bubbles(c, 620, dive_y - 40, t, n=6, spread=24)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, rays=7, strength=40, tint=30)


SCENES = {
    0: lambda c, tl, t, T: scene(c, tl, t, T, 700 + 400 * eio(tl / 10), 0 + 600 * eio(tl / 10), 1.0),
    1: lambda c, tl, t, T: scene(c, tl, t, T, 1700, 1050 + 60 * eio(tl / 8), 1.0 + 0.06 * eio(tl / 8)),
    2: lambda c, tl, t, T: scene(c, tl, t, T, 1700, 1150, 1.1 + 0.1 * eio(tl / 6), ring=T.ev(5, 0.2), eyes="wide", look=0.0),
    3: lambda c, tl, t, T: scene(c, tl, t, T, 1700, 1250 + 100 * eio(tl / 6), 1.15 + 0.2 * eio(tl / 7), candles=eio(tl / 2.5), eyes="wide", look=0.0,
                                 faces=eio((t - T.ls(8)) / 1.0)),
}
CAP_Y = {0: 300, 1: 300, 2: 300, 3: 300}
AMBIENCE = "under"


def SFX(T):
    return [("bubbles", T.ls(2)), ("bell", T.ev(5, 0.2)), ("bell", T.ev(5, 0.2) + 1.2), ("bell", T.ev(5, 0.2) + 2.4), ("hum", T.ls(6))]


if __name__ == "__main__":
    main(sys.modules[__name__])
