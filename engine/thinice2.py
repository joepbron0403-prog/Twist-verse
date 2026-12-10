"""THIN ICE - Part 2 (recap: A, run for the shore)."""
import sys, math, random
from serieskit import *
from thinice import tent

SLUG, TITLE, PAL, PART = "thin_ice_part2", "Thin Ice", "winter", "2/3"
QUESTION = ("TENT OR", "RUN?")
CHOICES = [("A", "STAY IN THE TENT"), ("B", "KEEP RUNNING")]
NEXT = "TOP COMMENT DECIDES PART 3"
LINES = [
    (0, "Most of you said run. So you run.", "MOST OF YOU SAID RUN. SO YOU RUN."),
    (0, "The crack follows you. Splitting the ice right behind your heels.", "THE CRACK FOLLOWS YOU. SPLITTING THE ICE RIGHT BEHIND YOUR HEELS."),
    (1, "Under your feet, the shapes are running too. Upside down. Keeping pace.", "UNDER YOUR FEET, THE SHAPES ARE RUNNING TOO. UPSIDE DOWN. KEEPING PACE."),
    (1, "With every step you take, a hand slaps the ice from below.", "WITH EVERY STEP YOU TAKE, A HAND SLAPS THE ICE FROM BELOW."),
    (2, "Then, up ahead, one of the tents lights up again.", "THEN, UP AHEAD, ONE OF THE TENTS LIGHTS UP AGAIN."),
    (2, "Someone is inside. Waving at you.", "SOMEONE IS INSIDE. WAVING AT YOU."),
    (3, "It's old Mr. Hale, from the bait shop. You've known him your whole life.", "IT'S OLD MR. HALE, FROM THE BAIT SHOP. YOU'VE KNOWN HIM YOUR WHOLE LIFE."),
    (3, "Quick, get in! They can't come through the floor in here.", "\"QUICK, GET IN! THEY CAN'T COME THROUGH THE FLOOR IN HERE.\"", "you"),
    (4, "You dive into the tent. It's warm. It smells like coffee.", "YOU DIVE INTO THE TENT. IT'S WARM. IT SMELLS LIKE COFFEE."),
    (4, "But the tent has no floor. Just ice. And a fishing hole, right in the middle.", "BUT THE TENT HAS NO FLOOR. JUST ICE. AND A FISHING HOLE, RIGHT IN THE MIDDLE."),
    (5, "Mr. Hale smiles at you. His beard is dripping. His lips are blue.", "MR. HALE SMILES AT YOU. HIS BEARD IS DRIPPING. HIS LIPS ARE BLUE."),
    (5, "And you suddenly remember. He went missing last winter.", "AND YOU SUDDENLY REMEMBER. HE WENT MISSING LAST WINTER."),
    (6, "Do you stay in the tent, or keep running?", "DO YOU STAY IN THE TENT, OR KEEP RUNNING?"),
]
WL = 1000


def runner(c, x, ice_top, s, t, eyes="wide", mouth="o", look=0.6):
    ph = t * 9
    k = math.sin(ph)
    person(c, x, ice_top - 5.6 * s - 6 * abs(k), s, light=-1, rim="#dfe8ff", rim2="#ffb46b", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", shoe="#2a2630",
           hair="#3a2420", legs=True, lean=10, hL=(-1.3 - 0.9 * k, 2.6 - 0.4 * k), hR=(1.3 - 0.9 * k, 2.6 + 0.4 * k),
           fL=(-0.4 + 1.2 * k, 5.6 - 0.5 * max(0, k)), fR=(0.4 - 1.2 * k, 5.6 - 0.5 * max(0, -k)), eyes=eyes, mouth=mouth, look=look)
    hy_ = ice_top - 5.6 * s - 6 * abs(k)
    c.drawPath(smooth([(x - 58 * s / 52, hy_ - 10), (x, hy_ - 82 * s / 52), (x + 58 * s / 52, hy_ - 10)], k=0.35), P("#e04a5a")); circle(c, x, hy_ - 80 * s / 52, 14 * s / 52, P("#ffffff"))


def run_scene(c, tl, t, T, slaps=False, crack=True):
    cam = Cam(c); cam.fx, cam.fy = 500, 1050; cam.z = 1.1; cam.y = 60 + 8 * math.sin(t * 9)
    scroll = t * 260
    cam.push(0.35); sky(c, T.pal, t, WL - 30, sun=(820, 300, 60), stars=True, moon=True); c.save(); c.translate(-(scroll * 0.1) % 600, 0); land(c, T.pal, WL - 30, t, snow=True); c.restore(); cam.pop()
    cam.push(0.85)
    c.save(); c.translate(-(scroll % 400), 0); under(c, T.pal, t, WL + 45); c.restore()
    if slaps or tl > 0:
        for i, dx in enumerate((-260, -120, 60)):
            walker(c, 470 + dx + 20 * math.sin(t * 2 + i), WL + 45, 42, t * 3, i)
    depth_fog(c, T.pal, WL + 300, H + 300, 160)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    if crack:
        pts = [(-100, WL - 12)]
        for i in range(14):
            x = -100 + i * 38
            pts.append((x, WL - 14 + 10 * math.sin(i * 2.7 + t * 3)))
        pts.append((440, WL - 14))
        c.drawPath(poly(pts, close=False), P("#ffffff", 240, stroke=4))
        c.drawPath(poly([(p[0], p[1] + 9) for p in pts], close=False), P("#5a8fb8", 200, stroke=3))
    runner(c, 470, WL - 30, 52, t)
    if slaps:
        step = (t * 9 / (2 * math.pi)) % 1.0
        a = step
        pale_hand(c, 520, WL + 70, 180, 0.7, 255 * (1 - a), arm=0)
        oval(c, 520, WL + 10, 30 + 120 * a, 8 + 20 * a, P("#ffffff", 180 * (1 - a), stroke=4))
    cam.pop()
    water_front(c, cam, T.pal, t, WL, ice=True, rays=4, strength=16, tint=60)
    snowfall(c, t, -100, WL - 30)


def s2(c, tl, t, T):   # a tent lights up ahead
    W2 = 1180
    on = T.ev(4, 0.5)
    cam = Cam(c); cam.fx, cam.fy = 820, 1100; cam.z = 1.0 + 0.3 * eio(tl / 7); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, T.pal, t, W2 - 30, sun=(250, 330, 70), stars=True, moon=True); land(c, T.pal, W2 - 30, t, snow=True); cam.pop()
    cam.push(0.6)
    under(c, T.pal, t, W2 + 45, reeds=False, floor=False)
    for i, (x, col) in enumerate(((700, "#c8503c"), (790, "#3a6ea8"), (880, "#d9a13a"), (960, "#5a9a6a"))):
        lit = (i == 2 and t > on) and not (on < t < on + 0.15)
        tent(c, x, W2 - 30, 0.42, col, 0.95 if lit else 0.0)
        if lit and t > T.ls(5):
            wv = math.sin(t * 6)
            c.drawLine(x + 2, W2 - 62, x + 10 + 8 * wv, W2 - 78, P("#3a2010", 220, stroke=3))
    cam.pop()
    cam.push(1.0); ice_slab(c, W2); runner(c, 300, W2 - 30, 40, t * 0.7, look=0.8); cam.pop()
    cam.push(0.7); submerge(c, T.pal, W2 + 45, 60); cam.pop()
    snowfall(c, t, -100, W2 - 30)


def hale(c, x, y, s, t, wet=0.0, wave=True):
    person(c, x, y, s, light=-1, rim="#ffd8a8", body="#d9772e", body_d="#a8561c", pants="#3a3550", shoe="#2a2630", hair="#e8e8e8",
           skin=SKIN_PALE if wet > 0.5 else "#f3c6a5", skin_d="#b0c2be" if wet > 0.5 else "#d9a184", legs=False,
           hR=(1.6, 0.6 + 0.6 * math.sin(t * 6)) if wave else (1.3, 3.0), hL=(-1.3, 3.0), eyes="open", mouth="smile", look=-0.6)
    c.drawPath(smooth([(x - 0.9 * s, y + 0.4 * s), (x, y + 1.5 * s), (x + 0.9 * s, y + 0.4 * s)], k=0.4), P("#f0f0f0"))
    if wet > 0:
        c.drawPath(smooth([(x - 0.25 * s, y + 0.55 * s), (x, y + 0.62 * s), (x + 0.25 * s, y + 0.55 * s)], close=False), P("#3a6ea8", 255 * wet, stroke=0.08 * s))
        for i in range(6):
            u = (t * 1.2 + i / 6) % 1.0
            circle(c, x - 0.5 * s + i * 0.2 * s, y + 1.5 * s + 1.2 * s * u, 3, P("#cfe6ff", 230 * (1 - u) * wet))


def s3(c, tl, t, T):   # Mr. Hale in the tent door
    W2 = 1250
    cam = Cam(c); cam.fx, cam.fy = 560, 1100; cam.z = 1.0 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, T.pal, t, W2 - 30, sun=(250, 330, 70), stars=True, moon=True); land(c, T.pal, W2 - 30, t, snow=True); cam.pop()
    cam.push(0.85); under(c, T.pal, t, W2 + 45, reeds=False, floor=False); submerge(c, T.pal, W2 + 45, 60); cam.pop()
    cam.push(1.0)
    ice_slab(c, W2)
    c.save(); c.translate(600, W2 - 30)
    glow(c, 0, -200, 520, "#ffb35a", 160)
    c.drawPath(poly([(-330, 0), (0, -520), (330, 0)]), P("#d9a13a"))
    c.drawPath(poly([(-110, 0), (0, -230), (110, 0)]), P("#ffcf7a"))
    c.restore()
    hale(c, 600, W2 - 30 - 200, 42, t, wet=0.0, wave=True)
    c.drawPath(poly([(490, W2 - 30), (600, W2 - 260), (710, W2 - 30)], close=False), P("#b88428", stroke=10))
    cam.pop()
    cam.push(1.2)
    person(c, 300, 1500, 80, light=1, rim="#ffd8a8", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", hair="#3a2420", legs=False,
           hL=(-1.3, 3.0), hR=(1.3, 3.0), breath=0.03 * math.sin(t * 7))
    circle(c, 300, 1500, 80 * 1.04, P("#3a2420"))
    c.drawPath(smooth([(300 - 89, 1490), (300, 1500 - 126), (300 + 89, 1490)], k=0.35), P("#e04a5a")); circle(c, 300, 1500 - 123, 21, P("#ffffff"))
    cam.pop()
    snowfall(c, t, -100, W2 - 30)


def s4(c, tl, t, T, final=False):   # inside the tent: no floor, a hole, Hale wet
    W2 = 1150
    wet = eio((t - T.ls(10)) / 0.8)
    cam = Cam(c); cam.fx, cam.fy = 560, 1100; cam.z = 1.0 + 0.12 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3) + (100 if final else 0)
    rect(c, -300, -300, W + 300, W2 - 30, P(shader=rad(560, 700, 1100, [(0, "#ffcf7a", 255), (0.6, "#c88a3a", 255), (1, "#6a3e18", 255)])))
    for x in range(-200, 1400, 160):
        c.drawLine(560, -200, x, W2 - 30, P("#a86a2a", 90, stroke=5))
    cam.push(0.85)
    under(c, T.pal, t, W2 + 45, reeds=False)
    if final or t > T.ls(10):
        q = eio((t - T.ls(11)) / 1.0) if not final else 1.0
        pale_face(c, 560, W2 + 160 - 40 * q, 58, smile=True, a=255 * max(q, 0.0), hair="#0a0f14")
    depth_fog(c, T.pal, W2 + 260, H + 300, 150)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, W2)
    oval(c, 560, W2 - 29, 70, 15, P("#0a2a3a"))
    rrect(c, 790, W2 - 120, 880, W2 - 30, 10, P("#5a6b8a"))
    hale(c, 835, W2 - 120 - 3.25 * 50, 50, t, wet=wet, wave=False)
    person(c, 300, W2 - 30 - 5.65 * 50, 50, light=1, rim="#ffd8a8", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", shoe="#2a2630", hair="#3a2420",
           legs=True, hL=(-1.2, 3.0), hR=(1.2, 3.0), eyes="wide" if wet > 0.3 else "open", mouth="o" if wet > 0.3 else "smile", look=0.8)
    hy_ = W2 - 30 - 5.65 * 50
    c.drawPath(smooth([(300 - 56, hy_ - 10), (300, hy_ - 79), (300 + 56, hy_ - 10)], k=0.35), P("#e04a5a")); circle(c, 300, hy_ - 77, 13, P("#ffffff"))
    cam.pop()
    water_front(c, cam, T.pal, t, W2, ice=True, rays=3, strength=12, tint=60)


SCENES = {0: lambda c, tl, t, T: run_scene(c, tl, t, T), 1: lambda c, tl, t, T: run_scene(c, tl, t, T, slaps=True), 2: s2, 3: s3,
          4: s4, 5: s4, 6: lambda c, tl, t, T: s4(c, tl, t, T, True)}
CAP_Y = {k: 330 for k in range(7)}
AMBIENCE = "wind"


def SFX(T):
    out = [("crack", T.ls(0) + 0.3), ("crack", T.ls(1) + 0.5)]
    out += [("knock", T.ls(3) + i * 0.7) for i in range(5)]
    out += [("click", T.ev(4, 0.5)), ("hum", T.ls(10))]
    return out


if __name__ == "__main__":
    smain(sys.modules[__name__])
