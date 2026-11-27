import sys, math
from talekit import *

SLUG, TITLE, PAL = "t04_grandpa", "Grandpa's Knock", "winter"
LINES = [
    (0, "Your grandpa taught you to ice fish on this lake.", "YOUR GRANDPA TAUGHT YOU TO ICE FISH ON THIS LAKE."),
    (0, "He had a secret knock, just for the two of you. Two quick. One slow.", "HE HAD A SECRET KNOCK, JUST FOR THE TWO OF YOU. TWO QUICK. ONE SLOW."),
    (1, "Ten years ago, he walked out onto the ice alone. At night.", "TEN YEARS AGO, HE WALKED OUT ONTO THE ICE ALONE. AT NIGHT."),
    (1, "They found his bucket. His rod. A hole in the ice. Never him.", "THEY FOUND HIS BUCKET. HIS ROD. A HOLE IN THE ICE. NEVER HIM."),
    (2, "Today, you're back. Same lake. Same spot.", "TODAY, YOU'RE BACK. SAME LAKE. SAME SPOT."),
    (2, "You drill the hole, drop the line, and wait.", "YOU DRILL THE HOLE, DROP THE LINE, AND WAIT."),
    (3, "Then, from right beneath you.", "THEN, FROM RIGHT BENEATH YOU."),
    (3, "Two quick knocks.", "TWO QUICK KNOCKS."),
    (3, "And one slow.", "AND ONE SLOW."),
    (4, "Nobody else knew that knock.", "NOBODY ELSE KNEW THAT KNOCK."),
]
QUESTION = "WOULD YOU KNOCK BACK?"
WL = 1000


def grandpa(c, x, t, s=46):
    rrect(c, x - 46, WL - 120, x + 46, WL - 30, 10, P("#5a6b8a"))
    hy_ = WL - 120 - 3.25 * s
    person(c, x, hy_, s, light=-1, rim="#dfe8ff", body="#8a3a2a", body_d="#6a2a1e", pants="#3a3550", hair="#e8e8e8", legs=True,
           hL=(-0.5, 2.8), hR=(1.4, 2.4), fL=(-0.9, 5.7), fR=(0.6, 5.7), eyes="open", mouth="smile", look=0.6)
    c.drawPath(smooth([(x - 40, hy_ + 30), (x, hy_ + 75), (x + 40, hy_ + 30)], k=0.4), P("#f0f0f0"))


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 500, 950; cam.z = 1.05 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, ice=True, sun=(820, 300, 60))
    cam.push(1.0)
    ice_slab(c, WL)
    oval(c, 620, WL - 29, 40, 9, P("#0a2a3a"))
    grandpa(c, 300, t)
    fisher(c, 520, WL, t, s=34, look=-0.6, mouth="smile", beanie="#3fa3d6", line_to=None, rod=False)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, ice=True, rays=4, strength=16, tint=60)
    snowfall(c, t, -100, WL - 30)
    rect(c, 0, 0, W, H, P("#d9b98a", 40, blend="multiply"))
    if tl > (T.ls(1) - T.span[0][0]) + 1.6:
        for i, d in enumerate((0, 0.25, 0.75)):
            a = t - (T.ev(1, 0.7) + d)
            if 0 < a < 0.7:
                oval(c, 620, WL - 29, 40 + 160 * eio(a / 0.7), 9 + 30 * eio(a / 0.7), P("#ffffff", 150 * (1 - a / 0.7), stroke=4))


def s1(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 1000; cam.z = 1.0 + 0.15 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, ice=True, sun=(820, 300, 60))
    cam.push(1.0)
    ice_slab(c, WL)
    oval(c, 600, WL - 29, 44, 10, P("#0a2a3a"))
    rrect(c, 400, WL - 120, 492, WL - 30, 10, P("#5a6b8a"))
    c.drawLine(470, WL - 125, 700, WL - 300, P("#3a2a20", stroke=6))
    if t > T.ls(2) + 1.0:
        for i in range(6):
            fx = 300 + i * 50 + 6 * math.sin(i)
            oval(c, fx, WL - 30, 12, 5, P("#9fb8d8", 160 * eio((t - T.ls(2) - 1.0 - i * 0.2) / 0.3)))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, ice=True, rays=4, strength=16, tint=60)
    snowfall(c, t, -100, WL - 30)


def s2(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 1000; cam.z = 1.05 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, ice=True, sun=(820, 300, 60))
    cam.push(1.0)
    ice_slab(c, WL)
    oval(c, 720, WL - 29, 42, 9, P("#0a2a3a"))
    fisher(c, 430, WL, t, look=0.6, line_to=(720, WL - 28))
    cam.pop()
    cam.push(0.85)
    c.drawLine(720, WL + 45, 720 + 10 * math.sin(t * 1.3), 1380, P("#dfefff", 200, stroke=2.5)); oval(c, 720 + 10 * math.sin(t * 1.3), 1390, 9, 16, P("#ff6b5a"))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, ice=True, rays=4, strength=16, tint=60)
    snowfall(c, t, -100, WL - 30)


KNOCKS = lambda T: [T.ev(7, 0.25), T.ev(7, 0.5), T.ev(8, 0.6)]


def s3(c, tl, t, T, final=False):
    KN = KNOCKS(T)
    jolt = sum(-10 * math.exp(-(t - k) * 14) * math.cos((t - k) * 40) for k in KN if t > k)
    cam = Cam(c); cam.fx, cam.fy = 440, 1050; cam.z = 1.15 + 0.15 * eio(tl / 6); cam.y = 6 * math.sin(t * 0.3) + jolt * 0.4 + (140 if final else 0)
    backdrop(c, cam, T.pal, t, WL, ice=True, sun=(820, 300, 60))
    cam.push(0.85)
    g = eio(tl / 2.0) if not final else 1.0
    c.save(); c.translate(440, WL + 46 + 80 * (1 - g))
    rrect(c, -34, 0, 34, 70, 26, P("#c9dbe0")); [rrect(c, -30 + i * 16, -40, -18 + i * 16, 10, 7, P("#c9dbe0")) for i in range(4)]
    c.restore()
    c.drawLine(380, 1700, 440, WL + 110 + 80 * (1 - g), P("#8a3a2a", stroke=44))
    c.drawLine(380, 1700, 440, WL + 110 + 80 * (1 - g), P("#6a2a1e", stroke=10))
    if final:
        pale_face(c, 360, 1380, 70, smile=True, a=200)
        c.drawPath(smooth([(320, 1410), (360, 1460), (400, 1410)], k=0.4), P("#e8e8e8", 200))
    depth_fog(c, T.pal, WL + 300, H + 300, 140)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    oval(c, 720, WL - 29, 42, 9, P("#0a2a3a"))
    st = max([math.exp(-(t - k) * 7) for k in KN if t > k] + [0])
    fisher(c, 440, WL, t, eyes="wide", mouth="o", look=0.0, hy=-0.2 * st, rod=not final, line_to=(720, WL - 28))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, ice=True, rays=4, strength=16, tint=60)
    for k in KN:
        a = t - k
        if 0 < a < 0.8:
            oval(c, 440, WL + 10, 40 + 300 * eio(a / 0.8), 12 + 40 * eio(a / 0.8), P("#ffffff", 150 * (1 - a / 0.8), stroke=5))
    snowfall(c, t, -100, WL - 30)


SCENES = {0: s0, 1: s1, 2: s2, 3: s3, 4: lambda c, tl, t, T: s3(c, tl, t, T, True)}
AMBIENCE = "wind"


def SFX(T):
    return [("knock", T.ev(1, 0.7)), ("knock", T.ev(1, 0.7) + 0.25), ("knock", T.ev(1, 0.7) + 0.75)] + [("knock", k) for k in KNOCKS(T)] + [("hum", T.ls(9))]


if __name__ == "__main__":
    main(sys.modules[__name__])
