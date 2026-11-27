import sys, math
from talekit import *

SLUG, TITLE, PAL = "t01_reflection", "The Reflection", "dusk"
LINES = [
    (0, "Every summer, your family rents the old cabin on Black Pine Lake.", "EVERY SUMMER, YOUR FAMILY RENTS THE OLD CABIN ON BLACK PINE LAKE."),
    (0, "And every summer, your grandmother says the same thing.", "AND EVERY SUMMER, YOUR GRANDMOTHER SAYS THE SAME THING."),
    (0, "Never look at your reflection after sunset.", "NEVER LOOK AT YOUR REFLECTION AFTER SUNSET."),
    (1, "Tonight, you're alone. And the lake is so still, it looks like glass.", "TONIGHT, YOU'RE ALONE. AND THE LAKE IS SO STILL, IT LOOKS LIKE GLASS."),
    (1, "You row out to the middle, and stop.", "YOU ROW OUT TO THE MIDDLE, AND STOP."),
    (2, "You lean over the side of the boat. There you are.", "YOU LEAN OVER THE SIDE OF THE BOAT. THERE YOU ARE."),
    (2, "You wave. It waves back.", "YOU WAVE. IT WAVES BACK."),
    (2, "You smile. It smiles back.", "YOU SMILE. IT SMILES BACK."),
    (3, "Then you stop smiling.", "THEN YOU STOP SMILING."),
    (3, "It doesn't.", "IT DOESN'T."),
    (3, "Its smile keeps growing. Wider than yours could ever go. And its eyes never blink.", "ITS SMILE KEEPS GROWING. WIDER THAN YOURS COULD EVER GO. AND ITS EYES NEVER BLINK."),
    (4, "Then slowly, your reflection reaches up toward the surface.", "THEN SLOWLY, YOUR REFLECTION REACHES UP TOWARD THE SURFACE."),
    (4, "Toward you.", "TOWARD YOU."),
    (4, "Your grandmother was right.", "YOUR GRANDMOTHER WAS RIGHT."),
]
QUESTION = "WOULD YOU PULL BACK, OR TAKE ITS HAND?"
WL = 930


def pair(c, t, T, you, refl, rock=0.0, grin=0.0):
    hR = (2.2, 0.8 + 0.6 * math.sin(t * 5)) if you.get("wave") else None
    kw = dict(eyes=you.get("eyes", "open"), mouth=you.get("mouth", "none"), look=0.0, tilt=12, look_down=0.6)
    c.save(); c.translate(0, 2 * WL); c.scale(1, -1)
    boat_custom(c, 560, WL + 8, rock, t, hR=hR, oars=False, eyes=refl.get("eyes", "open"), mouth=refl.get("mouth", "none"),
                look=0.0, tilt=12, look_down=0.6, skin="#cfd9d6" if refl.get("pale") else "#f3c6a5", skin_d="#b8c4c0" if refl.get("pale") else "#d9a184")
    if grin > 0:
        hx, hy = 560 + 12, WL + 8 - 230 + 11
        c.drawPath(smooth([(hx - 30 - 26 * grin, hy + 22), (hx, hy + 40 + 14 * grin), (hx + 30 + 26 * grin, hy + 22)], close=False), P("#200810", 255, stroke=5 + 3 * grin))
    c.restore()
    boat_custom(c, 560, WL + 8, rock, t, hR=hR, oars=False, **kw)


def s_cabin(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 400, 950; cam.z = 1.0 + 0.12 * eio(tl / 9); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, birds=True, trees=False)
    cam.push(0.8)
    cabin_shore(c, WL, t, x0=60, sc=1.1, fire=0.0, window=1.0)
    dock(c, WL, x1=700, piles=(420, 640)); dock_top(c, WL, x1=700)
    boat_custom(c, 600, WL + 8, 1.2 * math.sin(t), t, oars=False, s=40, hL=(-1.3, 3.0), hR=(1.3, 3.0)) if False else None
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.1)


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 560, 960; cam.z = 1.0 + 0.1 * eio(tl / 6); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, birds=True)
    p = eio(tl / 5.5)
    cam.push(1.0)
    c.save(); c.translate(0, 2 * WL); c.scale(1, -1)
    boat_custom(c, 260 + 300 * p, WL + 8, 1.5 * math.sin(t), t, row=1 - p, oars=True)
    c.restore()
    boat_custom(c, 260 + 300 * p, WL + 8, 1.5 * math.sin(t), t, row=1 - p, oars=True)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.2 * (1 - p), cx=260 + 300 * p)


def s1(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 560, 940; cam.z = 1.55 + 0.1 * eio(tl / 8); cam.y = 4 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL)
    wave = T.ls(6) - 0.2 < t < T.ls(7) - 0.1
    sm = t > T.ls(7)
    cam.push(1.0)
    pair(c, t, T, dict(wave=wave, mouth="smile" if sm else "none"), dict(mouth="smile" if sm else "none"))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.05, tint=45)


def s2(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 560, 1080; cam.z = 1.7 + 0.25 * eio(tl / 8); cam.y = 4 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL)
    pale = t > T.ls(10)
    cam.push(1.0)
    g = eio((t - T.ls(10)) / 2.5)
    pair(c, t, T, dict(mouth="flat" if t < T.ls(10) else "o", eyes="open" if t < T.ls(9) + 0.6 else "wide"), dict(mouth="smile", eyes="wide" if pale else "open", pale=pale), grin=g)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.05, tint=45)


def s3(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 600, 1000; cam.z = 1.5 + 0.2 * eio(tl / 6); cam.y = 4 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL)
    g = eio(tl / 3.5)
    cam.push(1.0)
    pair(c, t, T, dict(mouth="o", eyes="wide"), dict(mouth="smile", eyes="wide", pale=True), rock=-2 * g, grin=1.0)
    pale_hand(c, 760, WL + 220 - 260 * g, -15, 1.0, 255, arm=260)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.6 * g, cx=760, tint=45)
    ripple_rings(c, 760, WL + 3, t, T.ls(12) - 0.2)


SCENES = {0: s_cabin, 1: s0, 2: s1, 3: s2, 4: s3}


def SFX(T):
    return [("oars", T.ls(4) + i * 0.8) for i in range(5)] + [("hum", T.ls(9)), ("splash", T.ls(12) - 0.1)]


if __name__ == "__main__":
    main(sys.modules[__name__])
