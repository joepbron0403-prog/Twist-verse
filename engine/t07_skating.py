import sys, math
from talekit import *

SLUG, TITLE, PAL = "t07_skating", "Night Skating", "winter"
LINES = [
    (0, "This winter, the lake froze clear as glass.", "THIS WINTER, THE LAKE FROZE CLEAR AS GLASS."),
    (0, "You can see all the way down to the bottom.", "YOU CAN SEE ALL THE WAY DOWN TO THE BOTTOM."),
    (1, "You skate alone under the stars. Just you, and the sound of your blades.", "YOU SKATE ALONE UNDER THE STARS. JUST YOU, AND THE SOUND OF YOUR BLADES."),
    (2, "Then you see a face beneath the ice. Pale. Smiling.", "THEN YOU SEE A FACE BENEATH THE ICE. PALE. SMILING."),
    (2, "It's skating too. Upside down. Copying every move you make.", "IT'S SKATING TOO. UPSIDE DOWN. COPYING EVERY MOVE YOU MAKE."),
    (3, "You speed up. So does it.", "YOU SPEED UP. SO DOES IT."),
    (3, "You stop.", "YOU STOP."),
    (4, "It doesn't.", "IT DOESN'T."),
    (4, "It keeps going. Toward the shore. Toward the cabin.", "IT KEEPS GOING. TOWARD THE SHORE. TOWARD THE CABIN."),
    (4, "Where your family is sleeping.", "WHERE YOUR FAMILY IS SLEEPING."),
]
QUESTION = "WOULD YOU CHASE IT, OR WARN THEM?"
WL = 980


def world(c, cam, t, T, scroll, skater_on=True, speed=1.0, ghost=0.0, ghost_dx=0.0, stop=False, eyes="open", look=0.3, cabin=False):
    backdrop(c, cam, T.pal, t, WL, ice=True, sun=(250, 300, 60), reeds=True)
    cam.push(0.85)
    c.save(); c.translate(-(scroll % 400), 0)
    for i in range(6):
        oval(c, i * 400 + 120, H - 200, 90, 40, P("#062030"))
    c.restore()
    if ghost > 0:
        c.saveLayerAlpha(None, int(255 * ghost))
        walker(c, 470 + ghost_dx, WL + 45, 46, t * (0 if stop and ghost_dx == 0 else 1), pale=True)
        c.restore()
    cam.pop()
    cam.push(1.0)
    if cabin:
        cabin_shore(c, WL - 30, t, x0=760, sc=0.6, fire=0.0, window=1.0)
    ice_slab(c, WL, clear=True)
    c.save(); c.translate(-(scroll % 300), 0)
    for i in range(6):
        c.drawLine(i * 300, WL - 26, i * 300 + 160, WL - 26, P("#ffffff", 150, stroke=3))
    c.restore()
    if skater_on:
        skater(c, 470, WL - 30, 52, t, speed=speed, glide=not stop, eyes=eyes, look=look, mouth="o" if eyes == "wide" else "none")
    cam.pop()
    water_front(c, cam, T.pal, t, WL, ice=True, rays=4, strength=16, tint=45)
    snowfall(c, t, -100, WL - 30, 0.8)


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 1100; cam.z = 1.0 + 0.08 * eio(tl / 8); cam.y = 300 * (1 - eio(tl / 5))
    world(c, cam, t, T, tl * 40, skater_on=tl > 3.5)


def s1(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 470, 950; cam.z = 1.1 + 0.05 * math.sin(tl * 0.5); cam.y = 6 * math.sin(t * 0.3)
    world(c, cam, t, T, t * 160)


def s2(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 470, 1050; cam.z = 1.15 + 0.1 * eio(tl / 6); cam.y = 80 * eio(tl / 3)
    world(c, cam, t, T, t * 160, ghost=eio(tl / 1.5), eyes="wide" if tl > 1.2 else "open", look=0.0)


def s3(c, tl, t, T):
    stop_t = T.ls(6)
    sp = 1.8 if t < stop_t else 0.0
    cam = Cam(c); cam.fx, cam.fy = 470, 1050; cam.z = 1.2; cam.y = 80
    world(c, cam, t, T, 160 * T.span[3][0] + 300 * min(tl, stop_t - T.span[3][0]) , speed=1.8, ghost=1.0, stop=t > stop_t, eyes="wide", look=0.0)


def s4(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 620, 1050; cam.z = 1.1 - 0.05 * eio(tl / 5); cam.y = 60
    world(c, cam, t, T, 0, speed=0, ghost=1.0, ghost_dx=560 * eio(tl / 6), stop=True, eyes="wide", look=0.9, cabin=True)


SCENES = {0: s0, 1: s1, 2: s2, 3: s3, 4: s4}
CAP_Y = {0: 330, 1: 330, 2: 330, 3: 330, 4: 330}
AMBIENCE = "wind"


def SFX(T):
    out = [("skate", T.ls(2) + i * 0.9) for i in range(8)] + [("hum", T.ls(3))]
    out += [("skate", T.ls(5) + i * 0.5) for i in range(4)]
    return out


if __name__ == "__main__":
    main(sys.modules[__name__])
