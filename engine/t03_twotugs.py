import sys, math
from talekit import *

SLUG, TITLE, PAL = "t03_twotugs", "Two Tugs", "day"
LINES = [
    (0, "Diving rule number one. Two tugs on the rope means: everything's okay.", "DIVING RULE NUMBER ONE. TWO TUGS ON THE ROPE MEANS: EVERYTHING'S OKAY."),
    (0, "Your buddy stays on the boat and holds the line. You go down alone.", "YOUR BUDDY STAYS ON THE BOAT AND HOLDS THE LINE. YOU GO DOWN ALONE."),
    (1, "Twenty meters down, the water turns dark blue. Quiet.", "TWENTY METERS DOWN, THE WATER TURNS DARK BLUE. QUIET."),
    (1, "Then the rope tugs. Twice.", "THEN THE ROPE TUGS. TWICE."),
    (1, "Everything's okay. You keep going.", "EVERYTHING'S OKAY. YOU KEEP GOING."),
    (2, "Two more tugs. You look up to wave.", "TWO MORE TUGS. YOU LOOK UP TO WAVE."),
    (2, "Your buddy is on the boat. Waving back. With both hands.", "YOUR BUDDY IS ON THE BOAT. WAVING BACK. WITH BOTH HANDS."),
    (3, "So who's holding the rope?", "SO WHO'S HOLDING THE ROPE?"),
    (3, "You look down at your belt. The rope doesn't go up to the boat anymore.", "YOU LOOK DOWN AT YOUR BELT. THE ROPE DOESN'T GO UP TO THE BOAT ANYMORE."),
    (3, "It goes down. Into the dark.", "IT GOES DOWN. INTO THE DARK."),
    (4, "And it just tugged. Twice.", "AND IT JUST TUGGED. TWICE."),
]
QUESTION = "WOULD YOU CUT THE ROPE?"
WL = 520


def boat_top(c, x, t, buddy=None):
    c.save(); c.translate(x, WL + 4 * math.sin(t * 1.3))
    rect(c, -160, -60, 160, 0, P("#f4f4f4")); c.drawPath(smooth([(-160, 0), (160, 0), (120, 50), (-120, 50)], k=0.2), P("#d6463c"))
    rect(c, -60, -120, 50, -60, P("#e6e6e6"))
    if buddy:
        person(c, 100, -60 - 5.65 * 22, 22, light=1, rim="#fff3c9", body="#f2a541", body_d="#c97d22", hair="#3a2420", legs=True, **buddy)
    c.restore()


def tugs(t, times):
    return sum(14 * math.exp(-(t - k) * 9) * math.sin((t - k) * 30) for k in times if t > k)


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 800; cam.z = 1.0 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3) + 300 * eio((tl - 4) / 6)
    backdrop(c, cam, T.pal, t, WL, sun=(820, 220, 70), ocean=True, floor=False, reeds=False)
    cam.push(1.0)
    boat_top(c, 300, t, buddy=dict(hR=(1.6, 3.2), hL=(-1.2, 3.0)))
    y = WL + 260 + 500 * eio(tl / 8)
    c.drawPath(smooth([(330, WL + 30), (420, (WL + y) / 2), (560, y - 40)], close=False), P("#e8d8a8", 220, stroke=4))
    diver(c, 560, y, 52, t)
    bubbles(c, 575, y - 40, t, n=6, spread=24)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, rays=8, strength=60, tint=40)


def s1(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 540, 1100; cam.z = 1.1 + 0.08 * eio(tl / 8); cam.y = 400 + 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, ocean=True, floor=False, reeds=False)
    kt = [T.ev(3, 0.5), T.ev(3, 0.75)]
    j = tugs(t, kt)
    cam.push(1.0)
    c.drawPath(smooth([(470, 0), (520 + j * 0.5, 600), (560 + j, 1080)], close=False), P("#e8d8a8", 220, stroke=4))
    diver(c, 560, 1120 + j * 0.6, 56, t, eyes="open")
    bubbles(c, 575, 1080, t, n=6, spread=24)
    cam.pop()
    cam.push(0.85); rect(c, -300, WL + 300, W + 300, H + 600, P("#000814", 70)); cam.pop()
    water_front(c, cam, T.pal, t, WL, rays=8, strength=40, tint=40)


def s2(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 400, 700; cam.z = 1.15 + 0.15 * eio(tl / 6); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, ocean=True, floor=False, reeds=False)
    wav = t > T.ls(6) - 0.2
    cam.push(1.0)
    up = (1.4, -1.2 + 0.5 * math.sin(t * 7)) if wav else (1.6, 3.2)
    upL = (-1.4, -1.2 + 0.5 * math.sin(t * 7 + 1)) if wav else (-1.2, 3.0)
    boat_top(c, 300, t, buddy=dict(hR=up, hL=upL, eyes="open", mouth="smile"))
    c.drawPath(smooth([(330, WL + 30), (420, 900), (560, 1400)], close=False), P("#e8d8a8", 120, stroke=4))
    diver(c, 600, 1450, 56, t, eyes="wide" if t > T.ls(7) else "open", hands=((-1.6, 1.0), (2.0, -1.0 + 0.5 * math.sin(t * 6))))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, rays=8, strength=55, tint=40)


def s3(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 560, 1300; cam.z = 1.2 + 0.12 * eio(tl / 8); cam.y = 500 + 120 * eio(tl / 6)
    backdrop(c, cam, T.pal, t, WL, ocean=True, floor=False, reeds=False)
    cam.push(1.0)
    rect(c, -300, 1300, W + 300, H + 900, P(shader=lin(0, 1300, 0, 2200, [(0, "#021630", 0), (1, "#000206", 255)])))
    c.drawPath(smooth([(580, 1180), (600 + 10 * math.sin(t), 1600), (560, 2300)], close=False), P("#e8d8a8", 230, stroke=5))
    diver(c, 560, 1120, 56, t, eyes="wide", tilt=8, look=0.0)
    bubbles(c, 575, 1080, t, n=8, spread=24, rate=1.6)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, rays=5, strength=30, tint=40)


def s4(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 560, 1500; cam.z = 1.3 + 0.2 * eio(tl / 5); cam.y = 700
    backdrop(c, cam, T.pal, t, WL, ocean=True, floor=False, reeds=False)
    kt = [T.ev(10, 0.55), T.ev(10, 0.8)]
    j = tugs(t, kt)
    cam.push(1.0)
    rect(c, -300, 1300, W + 300, H + 900, P(shader=lin(0, 1300, 0, 2200, [(0, "#021630", 0), (1, "#000206", 255)])))
    c.drawPath(smooth([(580, 1180), (600 + j, 1600), (560 + j * 0.5, 2300)], close=False), P("#e8d8a8", 230, stroke=5))
    deep_eyes(c, 560, 2250, eio((t - kt[1]) / 0.8), w=260, size=0.8, body=False)
    diver(c, 560, 1120 + j * 1.2, 56, t, eyes="wide", tilt=8)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, rays=5, strength=25, tint=40)


SCENES = {0: s0, 1: s1, 2: s2, 3: s3, 4: s4}
CAP_Y = {0: 330, 1: 330, 2: 330, 3: 330, 4: 330}
AMBIENCE = "under"


def SFX(T):
    return [("tug", T.ev(3, 0.5)), ("tug", T.ev(3, 0.75)), ("tug", T.ev(5, 0.1)), ("tug", T.ev(5, 0.3)), ("hum", T.ls(7)),
            ("tug", T.ev(10, 0.55)), ("tug", T.ev(10, 0.8)), ("swell", T.ls(9))]


if __name__ == "__main__":
    main(sys.modules[__name__])
