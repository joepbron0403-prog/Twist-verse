import sys, math
from talekit import *

SLUG, TITLE, PAL = "t10_help", "Help", "night"
LINES = [
    (0, "Two in the morning. Someone is screaming out on the lake.", "TWO IN THE MORNING. SOMEONE IS SCREAMING OUT ON THE LAKE."),
    (0, "Help!", "\"HELP!\"", "friend"),
    (1, "You grab a flashlight, jump in the boat, and row toward the voice.", "YOU GRAB A FLASHLIGHT, JUMP IN THE BOAT, AND ROW TOWARD THE VOICE."),
    (1, "Help me! Please!", "\"HELP ME! PLEASE!\"", "friend"),
    (2, "But the voice keeps moving. Further out. Always just out of reach.", "BUT THE VOICE KEEPS MOVING. FURTHER OUT. ALWAYS JUST OUT OF REACH."),
    (2, "Your cabin is just a tiny light behind you now.", "YOUR CABIN IS JUST A TINY LIGHT BEHIND YOU NOW."),
    (3, "Then you stop rowing. Because you finally recognize the voice.", "THEN YOU STOP ROWING. BECAUSE YOU FINALLY RECOGNIZE THE VOICE."),
    (3, "It's yours.", "IT'S YOURS."),
    (4, "And now it's coming from right under the boat.", "AND NOW IT'S COMING FROM RIGHT UNDER THE BOAT."),
    (4, "Help me.", "\"HELP ME.\"", "below"),
]
QUESTION = "WOULD YOU LOOK UNDER THE BOAT?"
WL = 900


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 400, 950; cam.z = 1.0 + 0.12 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(820, 300, 64))
    cam.push(0.85)
    cabin_shore(c, WL, t, x0=40, sc=1.1, fire=0.0, window=1.0)
    dock(c, WL, x1=560, piles=(380, 540)); dock_top(c, WL, x1=560)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, tint=85)
    if t > T.ls(1) - 0.1:
        a = t - T.ls(1)
        if a < 1.5:
            for i in range(3):
                r = 40 + 200 * eio((a - i * 0.2) / 1.2)
                circle(c, 950, WL - 40, r, P("#ffffff", 100 * max(0, 1 - a / 1.5), stroke=3))


def rowing(c, tl, t, T, z, look=0.7, row=1.0, beam=0.7, eyes="open", cabin_k=0.0, mouth="none"):
    cam = Cam(c); cam.fx, cam.fy = 540, 950; cam.z = z; cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(820, 300, 64))
    cam.push(0.4)
    if cabin_k > 0:
        cabin_shore(c, WL, t, x0=-60, sc=0.3, fire=0.0, window=1.0)
    rrect(c, -200, WL - 140, W + 200, WL - 40, 50, P("#a9b8d8", 30, blur=18))
    cam.pop()
    cam.push(1.0)
    boat_custom(c, 470, WL + 8, 1.5 * math.sin(t * 1.2), t, row=row, look=look, eyes=eyes, mouth=mouth, **you_kw())
    if beam > 0:
        flashlight_beam(c, 560, WL - 120, math.radians(-8 + 10 * math.sin(t * 0.9)), 800, 0.14, 140 * beam)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, tint=85, disturb=0.3 * row, cx=470)


def s4(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 500, 1150; cam.z = 1.25 + 0.15 * eio(tl / 6); cam.y = 160 * eio(tl / 2.5)
    backdrop(c, cam, T.pal, t, WL, sun=(820, 300, 64), reeds=False)
    cam.push(0.85)
    q = eio(tl / 2.0)
    c.save(); c.translate(470, WL + 330 - 60 * q)
    person(c, 0, 0, 58, light=1, rim="#9fc4ff", body="#7a8a9a", body_d="#5a6a7a", pants="#4a5a6a", skin=SKIN_PALE, skin_d="#b0c2be", long_hair=True,
           hair="#0a0f14", legs=False, eyes="wide", mouth="smile", pupil=0.5, hL=(-1.6, 1.2 - 1.6 * q), hR=(1.6, 1.2 - 1.6 * q))
    c.restore()
    depth_fog(c, T.pal, WL + 500, H + 300, 150)
    cam.pop()
    cam.push(1.0)
    boat_custom(c, 470, WL + 8, 1.0 * math.sin(t * 1.2), t, row=0.0, look=0.0, eyes="wide", mouth="o", oars=False, hL=(-1.5, 3.0), hR=(1.5, 3.0), look_down=0.8, **you_kw())
    cam.pop()
    water_front(c, cam, T.pal, t, WL, tint=70)


SCENES = {
    0: s0,
    1: lambda c, tl, t, T: rowing(c, tl, t, T, 1.1 + 0.08 * eio(tl / 8), cabin_k=0.0),
    2: lambda c, tl, t, T: rowing(c, tl, t, T, 1.0, look=-0.7 if t > T.ls(5) else 0.7, cabin_k=1.0),
    3: lambda c, tl, t, T: rowing(c, tl, t, T, 1.3 + 0.2 * eio(tl / 6), row=0.0, look=0.0, eyes="wide", mouth="o" if t > T.ls(7) else "none"),
    4: s4,
}


def SFX(T):
    out = [("oars", T.ls(2) + i * 0.8) for i in range(10)] + [("click", T.ls(2) + 0.3), ("hum", T.ls(7)), ("bubbles", T.ls(9))]
    return out


if __name__ == "__main__":
    main(sys.modules[__name__])
