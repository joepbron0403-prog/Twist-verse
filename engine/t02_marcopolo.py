import sys, math
from talekit import *

SLUG, TITLE, PAL = "t02_marcopolo", "Marco Polo", "night"
LINES = [
    (0, "Summer camp. Midnight. You and three friends sneak down to the lake.", "SUMMER CAMP. MIDNIGHT. YOU AND THREE FRIENDS SNEAK DOWN TO THE LAKE."),
    (0, "The counselors said the water is off limits after dark. Nobody listens.", "THE COUNSELORS SAID THE WATER IS OFF LIMITS AFTER DARK. NOBODY LISTENS."),
    (1, "You play Marco Polo. You're it. Eyes closed.", "YOU PLAY MARCO POLO. YOU'RE IT. EYES CLOSED."),
    (1, "Marco!", "\"MARCO!\"", "you"),
    (1, "Polo!", "\"POLO!\"", "girl"),
    (1, "Polo!", "\"POLO!\"", "kid"),
    (1, "Polo!", "\"POLO!\"", "friend"),
    (1, "Polo.", "\"POLO.\"", "below"),
    (2, "Three friends. Four answers.", "THREE FRIENDS. FOUR ANSWERS."),
    (2, "And the last one came from right beneath your feet.", "AND THE LAST ONE CAME FROM RIGHT BENEATH YOUR FEET."),
    (3, "You open your eyes. Your friends are all standing on the dock.", "YOU OPEN YOUR EYES. YOUR FRIENDS ARE ALL STANDING ON THE DOCK."),
    (3, "Dry. Pale. Waving at you to get out.", "DRY. PALE. WAVING AT YOU TO GET OUT."),
    (4, "Then something under the water whispers again.", "THEN SOMETHING UNDER THE WATER WHISPERS AGAIN."),
    (4, "Marco.", "\"MARCO.\"", "below"),
]
QUESTION = "WOULD YOU ANSWER POLO?"
WL = 880
HEADS = [(300, "#6b3a20"), (420, "#e0b050"), (700, "#2a1d33")]


def tread(c, x, t, eyes="open", mouth="none", look=0.0):
    k = math.sin(t * 2.4)
    person(c, x, WL - 42 + 10 * math.sin(t * 1.4), 58, **you_kw(), hL=(-2.4 + 0.3 * math.sin(t * 2), 1.7), hR=(2.4 - 0.3 * math.sin(t * 2), 1.7),
           fL=(-0.7 + 0.25 * k, 5.5 - 0.3 * k), fR=(0.7 - 0.25 * k, 5.5 + 0.3 * k), legs=True, eyes=eyes, mouth=mouth, look=look)


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 950; cam.z = 1.0 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, 300, 70))
    cam.push(0.85)
    dock(c, WL, x1=380, piles=(80, 300)); dock_top(c, WL, x1=380)
    cam.pop()
    cam.push(1.0)
    heads(c, WL, t, [x for x, _ in HEADS] + [560], [col for _, col in HEADS] + ["#1c1426"])
    legs_under(c, WL, t, [x for x, _ in HEADS] + [560])
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.3, tint=85)


def s1(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 900; cam.z = 1.12 + 0.08 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, 300, 70))
    cam.push(1.0)
    heads(c, WL, t, [180, 880, 980], ["#6b3a20", "#e0b050", "#2a1d33"])
    tread(c, 540, t, eyes="closed", mouth="o" if T.ls(3) < t < T.ls(4) else "smile")
    if t > T.ls(7) - 0.2:
        q = eio((t - T.ls(7) + 0.2) / 0.8)
        pale_face(c, 560, WL + 520, 60, smile=True, a=200 * q, hair="#0a0f14")
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.4, tint=85)


def s2(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 1250; cam.z = 1.1 + 0.2 * eio(tl / 6); cam.y = 120 * eio(tl / 3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, 300, 70), reeds=False)
    cam.push(1.0)
    tread(c, 540, t, eyes="closed", mouth="none")
    pale_face(c, 560, WL + 460 - 40 * eio(tl / 4), 64, smile=True, a=235, hair="#0a0f14")
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.2, tint=70)


def s3(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 400, 900; cam.z = 1.0 + 0.1 * eio(tl / 6); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, 300, 70))
    cam.push(0.95)
    dock(c, WL, x1=420, piles=(80, 330)); dock_top(c, WL, x1=420)
    for i, (x, col) in enumerate(((90, "#d65a4a"), (210, "#5c8dd6"), (330, "#e0b050"))):
        wv = (1.3, 0.6 + 0.6 * math.sin(t * 6 + i))
        person(c, x, WL - 70 - 5.65 * 30, 30, light=1, rim="#bcd6ff", body=col, body_d="#1c2436", skin="#e8dcd6", skin_d="#cfc2bc", hair="#1a1420",
               legs=True, hR=wv, eyes="wide", mouth="o")
    cam.pop()
    cam.push(1.0)
    tread(c, 700, t, eyes="wide", mouth="o", look=-0.8)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.4, cx=700, tint=85)


def s4(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 700, 1300; cam.z = 1.2 + 0.2 * eio(tl / 6); cam.y = 150 * eio(tl / 2.5)
    backdrop(c, cam, T.pal, t, WL, sun=(800, 300, 70), reeds=False)
    cam.push(1.0)
    tread(c, 700, t, eyes="wide", mouth="o", look=0.0)
    q = eio(tl / 2.0)
    pale_face(c, 710, WL + 420 - 60 * q, 70, smile=True, a=255, hair="#0a0f14")
    deep_eyes(c, 700, 1800, eio((tl - 1.5) / 1.0), w=300, size=0.9)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.3, cx=700, tint=70)


SCENES = {0: s0, 1: s1, 2: s2, 3: s3, 4: s4}
CAP_Y = {2: 330, 4: 330}


def SFX(T):
    return [("splash", T.ls(0) + 1.0), ("splash", T.ls(0) + 1.6), ("hum", T.ls(8)), ("bubbles", T.ls(13))]


if __name__ == "__main__":
    main(sys.modules[__name__])
