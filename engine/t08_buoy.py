import sys, math
from talekit import *

SLUG, TITLE, PAL = "t08_buoy", "The Second Buoy", "dusk"
LINES = [
    (0, "There's one red buoy on Miller Lake. Just one. It marks the deepest point.", "THERE'S ONE RED BUOY ON MILLER LAKE. JUST ONE. IT MARKS THE DEEPEST POINT."),
    (0, "You've rowed past it every evening for years.", "YOU'VE ROWED PAST IT EVERY EVENING FOR YEARS."),
    (1, "Tonight, there are two.", "TONIGHT, THERE ARE TWO."),
    (1, "The new one is darker. And it's floating against the wind.", "THE NEW ONE IS DARKER. AND IT'S FLOATING AGAINST THE WIND."),
    (2, "You row closer.", "YOU ROW CLOSER."),
    (2, "It's not plastic. It's wet. And soft. And warm.", "IT'S NOT PLASTIC. IT'S WET. AND SOFT. AND WARM."),
    (3, "And it just blinked.", "AND IT JUST BLINKED."),
    (3, "The water around your boat starts to rise.", "THE WATER AROUND YOUR BOAT STARTS TO RISE."),
]
QUESTION = "WOULD YOU ROW AWAY, OR TOUCH IT?"
WL = 930


def thing(c, x, t, open_=0.0, body=0.0):
    if body > 0:
        c.saveLayerAlpha(None, int(255 * body))
        oval(c, x - 80, WL + 380, 640, 300, P("#06141c"))
        c.restore()
    c.save(); c.translate(x, WL + 4 * math.sin(t * 1.4))
    c.drawPath(smooth([(-60, 6), (-48, -64), (0, -84), (48, -64), (60, 6)], k=0.3), P("#3a2230"))
    c.drawPath(smooth([(-40, -30), (-30, -60), (10, -70), (-20, -50)], k=0.4), P("#5a3448"))
    if open_ > 0:
        oval(c, 4, -38, 34, 26 * open_, P("#f4e9c8"))
        oval(c, 8, -38, 8, 22 * open_, P("#120806"))
        glow(c, 4, -38, 90, "#ffe9b0", 90 * open_)
    c.drawPath(smooth([(-34, -38 - 26 * open_), (4, -60 - 4 * open_), (40, -38 - 26 * open_)], close=False), P("#2a1622", stroke=6))
    c.restore()


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 560, 960; cam.z = 1.0 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, birds=True)
    cam.push(1.0)
    buoy(c, 760, WL + 6, t)
    boat_custom(c, 160 + 260 * eio(tl / 9), WL + 8, 1.5 * math.sin(t), t, row=1.0)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.2, cx=300)


def s1(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 700, 960; cam.z = 1.1 + 0.15 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL)
    cam.push(1.0)
    buoy(c, 620, WL + 6, t)
    thing(c, 860 - 30 * eio(tl / 6), t)
    boat_custom(c, 330, WL + 8, 1.5 * math.sin(t), t, row=0.0, look=0.8, eyes="open")
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.1)


def s2(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 700, 940; cam.z = 1.45 + 0.2 * eio(tl / 7); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL)
    p = eio(tl / 2.5)
    cam.push(1.0)
    thing(c, 830, t)
    reach = eio((t - T.ls(5)) / 1.0)
    boat_custom(c, 440 + 140 * p, WL + 8, 1.2 * math.sin(t), t, row=1.0 - p, look=0.7, eyes="open" if t < T.ls(5) + 1.2 else "wide",
                hR=(2.4 + 0.6 * reach, 1.8 - 0.4 * reach) if reach > 0 else None, oars=reach <= 0)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.1)


def s3(c, tl, t, T):
    bl = T.ev(6, 0.4)
    cam = Cam(c); cam.fx, cam.fy = 700, 1050; cam.z = 1.5 + 0.1 * eio(tl / 6); cam.y = 6 * math.sin(t * 0.3) + 160 * eio((t - T.ls(7)) / 2)
    backdrop(c, cam, T.pal, t, WL)
    op = 0.0 if t < bl else (0.15 if t < bl + 0.18 else eio((t - bl - 0.18) / 0.3))
    rise = eio((t - T.ls(7)) / 3.0)
    cam.push(1.0)
    thing(c, 830, t, open_=op, body=rise)
    boat_custom(c, 580, WL + 8 - 10 * rise, 1.2 * math.sin(t) - 4 * rise, t, row=0.0, look=0.7, eyes="wide", mouth="o", oars=False,
                hR=(1.4, 1.6), hL=(-1.4, 1.6))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.3 + 0.7 * rise, cx=700)
    if rise > 0:
        ripple_rings(c, 700, WL + 3, t, T.ls(7))


SCENES = {0: s0, 1: s1, 2: s2, 3: s3}


def SFX(T):
    return [("oars", T.ls(0) + i * 0.8) for i in range(6)] + [("oars", T.ls(4) + i * 0.8) for i in range(2)] + [("hum", T.ls(6)), ("swell", T.ls(7))]


if __name__ == "__main__":
    main(sys.modules[__name__])
