"""STILL WATER - Part 2 (recap: A, swim for the shore)."""
import sys, math, random
from serieskit import *
from stillwater import raft, shore, swimmer, splash

SLUG, TITLE, PAL, PART = "still_water_part2", "Still Water", "night", "2/3"
QUESTION = ("FIRE OR", "CABIN?")
CHOICES = [("A", "SIT DOWN BY THE FIRE"), ("B", "RUN FOR THE CABIN")]
NEXT = "TOP COMMENT DECIDES PART 3"
LINES = [
    (0, "Most of you said swim for the shore. So you dive in.", "MOST OF YOU SAID SWIM FOR THE SHORE. SO YOU DIVE IN."),
    (0, "The water closes over your head. Warm. It's always so warm.", "THE WATER CLOSES OVER YOUR HEAD. WARM. IT'S ALWAYS SO WARM."),
    (1, "You swim faster than you have ever swum in your life.", "YOU SWIM FASTER THAN YOU HAVE EVER SWUM IN YOUR LIFE."),
    (1, "Below you, the two eyes follow. Not chasing. Just keeping up.", "BELOW YOU, THE TWO EYES FOLLOW. NOT CHASING. JUST KEEPING UP."),
    (2, "Halfway there, the flashlight on the shore goes out.", "HALFWAY THERE, THE FLASHLIGHT ON THE SHORE GOES OUT."),
    (2, "And your friend's voice is suddenly very close. Right next to you. In the water.", "AND YOUR FRIEND'S VOICE IS SUDDENLY VERY CLOSE. RIGHT NEXT TO YOU. IN THE WATER."),
    (3, "Keep swimming. Don't look at me.", "\"KEEP SWIMMING. DON'T LOOK AT ME.\"", "you"),
    (3, "But your friend can't be in the water. He was on the shore. He was always on the shore.", "BUT YOUR FRIEND CAN'T BE IN THE WATER. HE WAS ON THE SHORE. HE WAS ALWAYS ON THE SHORE."),
    (4, "Your feet touch sand. You crawl onto the beach, gasping.", "YOUR FEET TOUCH SAND. YOU CRAWL ONTO THE BEACH, GASPING."),
    (4, "The campfire is burning again. Your friends are sitting around it. Laughing.", "THE CAMPFIRE IS BURNING AGAIN. YOUR FRIENDS ARE SITTING AROUND IT. LAUGHING."),
    (5, "There are four of them around the fire.", "THERE ARE FOUR OF THEM AROUND THE FIRE."),
    (5, "You came here with three.", "YOU CAME HERE WITH THREE."),
    (5, "And the fourth one is soaking wet.", "AND THE FOURTH ONE IS SOAKING WET."),
    (6, "Do you sit down by the fire, or run for the cabin?", "DO YOU SIT DOWN BY THE FIRE, OR RUN FOR THE CABIN?"),
]


def s0(c, tl, t, T):   # dive off the raft
    WL = 960
    cam = Cam(c); cam.fx, cam.fy = 560, 1050; cam.z = 1.05 + 0.08 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3) + 160 * eio((tl - 2.5) / 3)
    backdrop(c, cam, T.pal, t, WL, reeds=False)
    dive = eio((tl - 1.0) / 1.2)
    cam.push(0.85)
    deep_eyes(c, 560, 1800, 0.6, w=320)
    depth_fog(c, T.pal, 1300, H + 500, 100)
    cam.pop()
    cam.push(1.0)
    raft(c, 560, WL - 2, 1.4, 1.2 * math.sin(t * 1.2))
    yy = WL - 260 + 520 * dive
    c.save(); c.translate(560, yy); c.rotate(180 * dive)
    person(c, 0, -120, 54, **you_kw(), hL=(-0.6, -1.6 * dive + 2.6 * (1 - dive)), hR=(0.6, -1.6 * dive + 2.6 * (1 - dive)), legs=True,
           fL=(-0.4, 5.7), fR=(0.4, 5.7), eyes="closed" if dive > 0.3 else "wide", mouth="o")
    c.restore()
    if 0.4 < dive < 1.0 or tl - 2.2 < 0.8:
        splash(c, 560, WL - 4, t, 1.6 * (1 - eio((tl - 2.2) / 0.8)))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=dive * (1 - eio((tl - 3) / 2)), cx=560, tint=85)
    ripple_rings(c, 560, WL + 2, t, 2.0, col="#cfe0ff")


def s1(c, tl, t, T):   # crawl, eyes following
    WL = 900
    cam = Cam(c); cam.fx, cam.fy = 540, 1100; cam.z = 1.05; cam.y = 160 + 6 * math.sin(t * 0.5)
    scroll = tl * 150
    cam.push(0.3); sky(c, T.pal, t, WL, sun=(800, 330, 70), stars=True, moon=True); c.save(); c.translate(-scroll * 0.15, 0); land(c, T.pal, WL, t); c.restore(); cam.pop()
    cam.push(0.85)
    c.save(); c.translate(-(scroll % 300), 0); under(c, T.pal, t, WL, reeds=True); c.restore()
    op = eio((t - T.ls(3)) / 0.8)
    deep_eyes(c, 500 + 30 * math.sin(t * 0.7), 1700, max(op, 0.35), w=300, size=0.9)
    depth_fog(c, T.pal, 1200, H + 400, 90)
    cam.pop()
    cam.push(1.0)
    swimmer(c, 470, WL + 18, 52, t, speed=1.7, look=0.6, eyes="wide", mouth="o")
    splash(c, 600, WL - 4, t, 0.9)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.9, cx=470, tint=85)


def s2(c, tl, t, T):   # flashlight goes out; wide
    WL = 1130
    off = T.ev(4, 0.5)
    cam = Cam(c); cam.fx, cam.fy = 380, 1050; cam.z = 1.0 + 0.12 * eio(tl / 6); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.25); sky(c, T.pal, t, WL, sun=(860, 300, 64), stars=True, moon=True); land(c, T.pal, WL - 30, t, trees=False); cam.pop()
    cam.push(0.6)
    under(c, T.pal, t, WL, reeds=False, floor=False)
    fl = 1.0 if t < off else (0.25 if t < off + 0.12 else (0.8 if t < off + 0.22 else 0.0))
    shore(c, WL, t, fire=0.0, friends=0.0, scale=0.9, x0=60, window=0.0, flashlight=fl)
    cam.pop()
    cam.push(1.0)
    swimmer(c, 640, WL + 14, 30, t, speed=1.4, look=-0.6, eyes="wide", mouth="o")
    cam.pop()
    cam.push(0.7); submerge(c, T.pal, WL + 3, 85); surface(c, T.pal, t, WL, disturb=0.6, cx=640); cam.pop()


def s3(c, tl, t, T):   # the voice right next to you
    WL = 900
    cam = Cam(c); cam.fx, cam.fy = 560, 900; cam.z = 1.35 + 0.15 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, 330, 70), reeds=False)
    q = eio(tl / 1.5)
    cam.push(1.0)
    swimmer(c, 470, WL + 18, 52, t, speed=0.6, look=0.9, eyes="wide", mouth="o")
    c.saveLayerAlpha(None, int(255 * q))
    pale_face(c, 760, WL + 22, 56, smile=True, hair="#2a1d16")
    c.restore()
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.5, cx=600, tint=85)


def s4(c, tl, t, T):   # crawling onto the beach, fire burning again
    WL = 1250
    cam = Cam(c); cam.fx, cam.fy = 600, 1100; cam.z = 1.25 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, T.pal, t, WL, sun=(250, 380, 80), stars=True, moon=True); cam.pop()
    cam.push(0.8)
    shore(c, WL, t, fire=1.0, friends=1.0, scale=1.4, x0=40)
    cam.pop()
    cam.push(1.0)
    rect(c, -300, WL - 20, W + 300, H + 300, P(shader=lin(0, WL - 20, 0, H, [(0, "#2a2438", 255), (1, "#120f1c", 255)])))
    crawl = eio(tl / 3.0)
    person(c, 760 - 80 * crawl, 1480 - 60 * crawl, 60, **you_kw(), legs=True, lean=60 - 40 * crawl, hL=(-1.6, 4.6), hR=(1.2, 4.4),
           fL=(-0.4, 5.6), fR=(0.6, 5.6), eyes="wide", mouth="o", breath=0.04 * math.sin(t * 8))
    for i in range(10):
        u = (t * 1.3 + i / 10) % 1.0
        circle(c, 720 + i * 8, 1500 + 90 * u, 3, P("#cfe6ff", 200 * (1 - u)))
    cam.pop()
    vignette(c, 0.3)


def s5(c, tl, t, T):   # four around the fire, the fourth is wet
    WL = 1250
    cam = Cam(c); cam.fx, cam.fy = 480, 1100; cam.z = 1.6 + 0.25 * eio(tl / 9); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, T.pal, t, WL, sun=(250, 380, 80), stars=True, moon=True); cam.pop()
    cam.push(0.8)
    shore(c, WL, t, fire=1.0, friends=1.0, scale=1.4, x0=40)
    rect(c, -300, WL - 20, W + 300, H + 600, P(shader=lin(0, WL - 20, 0, H, [(0, "#2a2438", 255), (1, "#120f1c", 255)])))
    for i in range(6):
        rrect(c, 40 + 1.4 * 330 - 40 + 6 * math.sin(t * 3 + i), WL + 30 + i * 22, 40 + 1.4 * 330 + 40 - 6 * math.sin(t * 2 + i), WL + 34 + i * 22, 2, P("#ffb347", 90 - i * 14))
    wet = eio((t - T.ls(12)) / 0.8)
    fx, fy = 40 + 1.4 * 400, WL + 1.4 * (-112) - 6
    person(c, fx, fy, 1.4 * 13, light=1, rim="#ffb347", body="#e05a7a", body_d="#b23d5c", hair="#1c1426", long_hair=True,
           skin=SKIN_PALE if wet > 0.5 else "#f3c6a5", legs=True, look=-0.8 * wet, eyes="wide", mouth="smile")
    for i in range(8):
        u = (t * 1.1 + i / 8) % 1.0
        circle(c, fx - 12 + i * 3, fy + 40 + 60 * u, 2.2, P("#cfe6ff", 220 * (1 - u) * max(0.3, wet)))
    cam.pop()
    vignette(c, 0.3)


SCENES = {0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s5}
CAP_Y = {k: 470 for k in range(7)}
CAP_Y[0] = 330


def SFX(T):
    out = [("splash", T.ev(0, 0.35) + 1.2), ("hum", T.ls(3))]
    out += [("splash", T.ls(2) + i * 0.31) for i in range(14)]
    out += [("click", T.ev(4, 0.5)), ("bubbles", T.ls(6))]
    return out


if __name__ == "__main__":
    smain(sys.modules[__name__])
