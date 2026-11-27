import sys, math
from talekit import *

SLUG, TITLE, PAL = "t09_headcount", "Headcount", "day"
LINES = [
    (0, "You're the lifeguard at Pine Lake. Your job is simple. Count the heads.", "YOU'RE THE LIFEGUARD AT PINE LAKE. YOUR JOB IS SIMPLE. COUNT THE HEADS."),
    (1, "Eleven kids in the water. Eleven heads.", "ELEVEN KIDS IN THE WATER. ELEVEN HEADS."),
    (1, "You count again. Twelve.", "YOU COUNT AGAIN. TWELVE."),
    (1, "Again. Eleven.", "AGAIN. ELEVEN."),
    (1, "Again. Twelve.", "AGAIN. TWELVE."),
    (2, "One of them doesn't bob with the waves. It just stares at you.", "ONE OF THEM DOESN'T BOB WITH THE WAVES. IT JUST STARES AT YOU."),
    (2, "Pale. Wet hair over its face.", "PALE. WET HAIR OVER ITS FACE."),
    (3, "You blow the whistle. Everybody out!", "YOU BLOW THE WHISTLE. EVERYBODY OUT!"),
    (3, "Eleven kids climb onto the dock, laughing.", "ELEVEN KIDS CLIMB ONTO THE DOCK, LAUGHING."),
    (4, "And the twelfth head slowly sinks.", "AND THE TWELFTH HEAD SLOWLY SINKS."),
    (4, "Without a single ripple.", "WITHOUT A SINGLE RIPPLE."),
]
QUESTION = "WOULD YOU COME BACK TO WORK TOMORROW?"
WL = 1080
XS = [150, 230, 320, 410, 500, 590, 680, 760, 850, 930, 1010]
COLS = ["#6b3a20", "#e0b050", "#2a1d33", "#c84a5a", "#6b3a20", "#3a2420", "#e0b050", "#2a1d33", "#c8763a", "#6b3a20", "#3a2420"]
PALE_X = 545


def scene(c, tl, t, T, z, fx, fy, cy=0.0, numbers=None, pale=0.0, kids_in=True, sink=0.0, guard_eyes="open"):
    cam = Cam(c); cam.fx, cam.fy = fx, fy; cam.z = z; cam.y = cy + 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(820, 260, 70))
    cam.push(0.95)
    dock(c, WL, x1=260, piles=(60, 220)); dock_top(c, WL, x1=260)
    guard_chair(c, 140, WL - 70, 260)
    person(c, 140, WL - 70 - 276 - 3.3 * 34, 34, light=1, rim="#fff3c9", body="#e14b3c", body_d="#b8382c", hair="#3a2420", legs=False,
           hL=(-1.2, 3.0), hR=(1.0, 0.6) if T.ls(7) < t < T.ls(8) else (1.2, 3.0), eyes=guard_eyes, look=0.8)
    if not kids_in:
        for i in range(11):
            x = 20 + i * 22
            person(c, x, WL - 70 - 5.65 * 12, 12, light=1, rim="#fff3c9", body=COLS[i], body_d="#1c2436", hair=COLS[(i + 3) % 11], legs=True, mouth="smile")
    cam.pop()
    cam.push(1.0)
    if kids_in:
        xs = XS[:]; cols = COLS[:]
        heads(c, WL, t, xs, cols)
        legs_under(c, WL, t, xs, depth=130)
    if pale > 0 and sink < 1:
        c.saveLayerAlpha(None, int(255 * pale))
        heads(c, WL + 140 * sink, 0, [PALE_X], ["#000"], pale=0)
        c.restore()
    if numbers:
        f = font(40)
        for i, x in enumerate(numbers):
            s_ = str(i + 1)
            circle(c, x, WL - 80, 30, P("#ffffff", 230)); c.drawString(s_, x - f.measureText(s_) / 2, WL - 66, f, P("#1b2a4a"))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, rays=8, strength=55, tint=40, disturb=0.0 if sink > 0 else 0.5)


def counted(t, start, xs, dur):
    n = int(min(len(xs), max(0, (t - start) / dur * len(xs)) + 0.999))
    return xs[:n]


def s1(c, tl, t, T):
    allx = sorted(XS + [PALE_X])
    if t < T.ls(2):
        nums = counted(t, T.ls(1), XS, T.M["durs"][1])
        pale = 0.0
    elif t < T.ls(3):
        nums = counted(t, T.ls(2), allx, T.M["durs"][2]); pale = 1.0
    elif t < T.ls(4):
        nums = counted(t, T.ls(3), XS, T.M["durs"][3]); pale = 0.0
    else:
        nums = counted(t, T.ls(4), allx, T.M["durs"][4]); pale = 1.0
    scene(c, tl, t, T, 1.15, 560, 1050, numbers=nums, pale=pale)


SCENES = {
    0: lambda c, tl, t, T: scene(c, tl, t, T, 1.0 + 0.08 * eio(tl / 6), 540, 1000),
    1: s1,
    2: lambda c, tl, t, T: scene(c, tl, t, T, 1.6 + 0.3 * eio(tl / 6), PALE_X, WL, pale=1.0, guard_eyes="wide"),
    3: lambda c, tl, t, T: scene(c, tl, t, T, 1.05, 540, 1000, pale=1.0, kids_in=t < T.ls(8), guard_eyes="wide"),
    4: lambda c, tl, t, T: scene(c, tl, t, T, 1.3 + 0.2 * eio(tl / 5), PALE_X, WL + 100, cy=120 * eio(tl / 3), pale=1.0, kids_in=False,
                                 sink=eio(tl / 3.0), guard_eyes="wide"),
}
CAP_Y = {k: 400 for k in range(5)}


def SFX(T):
    return [("splash", T.ls(0) + i * 1.1) for i in range(4)] + [("hum", T.ls(5)), ("whistle", T.ls(7) + 0.4), ("splash", T.ls(8) + 0.3)]


if __name__ == "__main__":
    main(sys.modules[__name__])
