"""THIN ICE - Part 1. Locked lake split-view style, winter palette, V3 voice."""
import sys, os, math, random, json, subprocess
import numpy as np
import soundfile as sf
from kz import *
from lakekit import *
from scipy.signal import butter, sosfilt

OUT = "/home/claude/kz/thinice"
os.makedirs(OUT, exist_ok=True)
PAL = PALS["winter"]
ACC = PAL["acc"]
SERIES = "THIN ICE"

LINES = [
    (0, "Every winter, the whole town goes ice fishing on Lake Morrow.", "EVERY WINTER, THE WHOLE TOWN GOES ICE FISHING ON LAKE MORROW."),
    (0, "And every winter, one person doesn't come home.", "AND EVERY WINTER, ONE PERSON DOESN'T COME HOME."),
    (1, "This year, you set up alone. Far away from the others.", "THIS YEAR, YOU SET UP ALONE. FAR AWAY FROM THE OTHERS."),
    (1, "You drill your hole, drop your line, and wait.", "YOU DRILL YOUR HOLE, DROP YOUR LINE, AND WAIT."),
    (1, "The others are just tiny lights now. Half a mile away.", "THE OTHERS ARE JUST TINY LIGHTS NOW. HALF A MILE AWAY."),
    (2, "For an hour, nothing.", "FOR AN HOUR, NOTHING."),
    (2, "The ice groans under you. That's normal, you tell yourself.", "THE ICE GROANS UNDER YOU. THAT'S NORMAL, YOU TELL YOURSELF."),
    (2, "Then the line goes tight. Way too tight. Like something is pulling it straight down.", "THEN THE LINE GOES TIGHT. WAY TOO TIGHT. LIKE SOMETHING IS PULLING IT STRAIGHT DOWN."),
    (3, "It snaps.", "IT SNAPS."),
    (3, "And the hole starts to bubble.", "AND THE HOLE STARTS TO BUBBLE."),
    (4, "You look back at the other tents. Their lights are going out. One by one.", "YOU LOOK BACK AT THE OTHER TENTS. THEIR LIGHTS ARE GOING OUT. ONE BY ONE."),
    (4, "Nobody screams. Nobody runs. They're just gone.", "NOBODY SCREAMS. NOBODY RUNS. THEY'RE JUST GONE."),
    (5, "Under the ice, you see them.", "UNDER THE ICE, YOU SEE THEM."),
    (5, "Shapes. Walking upside down beneath the ice. Toward you.", "SHAPES. WALKING UPSIDE DOWN BENEATH THE ICE. TOWARD YOU."),
    (5, "Dozens of them. And every single one is looking up. At you.", "DOZENS OF THEM. AND EVERY SINGLE ONE IS LOOKING UP. AT YOU."),
    (6, "Then the ice around you cracks. In a perfect circle.", "THEN THE ICE AROUND YOU CRACKS. IN A PERFECT CIRCLE."),
    (6, "Run for the shore, or stay perfectly still?", "RUN FOR THE SHORE, OR STAY PERFECTLY STILL?"),
]
QUESTION = ("RUN OR", "FREEZE?")
CHOICES = [("A", "RUN FOR THE SHORE"), ("B", "STAY PERFECTLY STILL")]
CARD = 6.0


def build_voice():
    mp = f"{OUT}/tts.json"
    key = [repr(VOICES["V3"]), [l[1] for l in LINES]]
    if os.path.exists(mp) and json.load(open(mp))["key"] == key:
        return json.load(open(mp))
    from kokoro_onnx import Kokoro
    K = Kokoro("/home/claude/tts/kokoro-v1.0.int8.onnx", "/home/claude/tts/voices-v1.0.bin")
    v = VOICES["V3"]
    narr = sum(K.get_voice_style(n) * w for n, w in v["mix"]).astype(np.float32)
    durs = []
    for i, L_ in enumerate(LINES):
        s, sr = K.create(L_[1], voice=narr, speed=v["speed"], lang="en-us")
        s = np.asarray(s, np.float32)
        s = s + v["warm"] * sosfilt(butter(2, 300, "lowpass", fs=sr, output="sos"), s)
        idx = np.where(np.abs(s) > 0.012 * np.abs(s).max())[0]
        s = s[max(idx[0] - int(0.02 * sr), 0): idx[-1] + int(0.06 * sr)]
        sf.write(f"{OUT}/line{i:02d}.wav", s, sr)
        durs.append(len(s) / sr)
    m = {"key": key, "durs": durs, "sr": sr}
    json.dump(m, open(mp, "w"))
    return m


M = build_voice()
starts, t = [], 0.5
prev = None
for (sc, *_), d in zip(LINES, M["durs"]):
    if prev is not None:
        t += 0.6 if sc != prev else 0.35
    starts.append(t); t += d; prev = sc
CARD_T = t + 0.5
TOTAL = CARD_T + CARD
SCN = {}
for i, L_ in enumerate(LINES):
    SCN.setdefault(L_[0], starts[i] - (0.3 if i else 0.5))
SCN[0] = 0.0
ORDER = sorted(SCN)
SPAN = {k: (SCN[k], SCN[ORDER[j + 1]] if j + 1 < len(ORDER) else TOTAL) for j, k in enumerate(ORDER)}
WORDS = []
for i, L_ in enumerate(LINES):
    ws = L_[2].split(); wt = [len(w) + 1.5 for w in ws]; acc = starts[i]
    for w, x in zip(ws, wt):
        d = M["durs"][i] * x / sum(wt)
        WORDS.append((w, acc, acc + d)); acc += d
ls = lambda i: starts[i]
TIGHT = ls(7) + M["durs"][7] * 0.25
SNAP = ls(8) + 0.1
CRACK = ls(15) + M["durs"][15] * 0.3


# ================================================================ props
def ice_slab(c, WL):
    rect(c, -300, WL - 30, W + 300, WL + 45, P(shader=lin(0, WL - 30, 0, WL + 45, [(0, "#f2fbff", 255), (0.3, "#cfe7f6", 255), (1, "#8fb7d4", 255)])))
    rect(c, -300, WL - 34, W + 300, WL - 24, P("#ffffff"))
    r = random.Random(3)
    for i in range(14):
        x = r.uniform(-100, W + 100)
        c.drawLine(x, WL - 20, x + r.uniform(-60, 60), WL + 40, P("#b9d6ea", 140, stroke=2))


def snowfall(c, t, top=-100, bottom=2000, k=1.0):
    for x0, y0, r, ph in SNOW_P:
        x = (x0 * W + 30 * math.sin(t * 0.8 + ph)) % W
        y = top + (y0 * (bottom - top) + t * 55 * r / 3) % (bottom - top)
        circle(c, x, y, r * k, P("#ffffff", 200))


def tent(c, x, y, sc, col, light):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    if light > 0:
        glow(c, 0, -40, 160, "#ffb35a", 150 * light)
    c.drawPath(poly([(-70, 0), (0, -110), (70, 0)]), P(col))
    c.drawPath(poly([(-20, 0), (0, -46), (20, 0)]), P("#ffcf7a" if light > 0.5 else "#1a2030"))
    c.restore()


def bucket_fisher(c, x, WL, t, tug=0.0, eyes="open", mouth="none", look=0.5, lean=0.0, hy=0.0, rod=True, rod_bend=0.0, line_to=None):
    rrect(c, x - 50, WL - 130, x + 50, WL - 30, 10, P("#d65a4a"))
    rect(c, x - 54, WL - 136, x + 54, WL - 124, P("#b8483a"))
    s = 52
    hy_ = WL - 130 - 3.25 * s
    person(c, x, hy_, s, light=-1, rim="#dfe8ff", rim2="#ffb46b", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", shoe="#2a2630",
           hL=(-0.5, 2.8), hR=(1.4, 2.4), fL=(-0.9, 5.7), fR=(0.6, 5.7), legs=True, hair="#3a2420",
           eyes=eyes, mouth=mouth, look=look, lean=lean, hy=hy, blink=(eyes == "open" and (t % 2.4) < 0.12))
    c.drawPath(smooth([(x - 58, hy_ - 10), (x, hy_ - 82), (x + 58, hy_ - 10)], k=0.35), P("#e04a5a"))
    circle(c, x, hy_ - 80, 14, P("#ffffff"))
    if rod:
        hx, hyy = x + 1.4 * s, hy_ + 2.4 * s
        tip = (x + 290, WL - 330 + 120 * rod_bend)
        c.drawPath(smooth([(hx, hyy), (x + 190, WL - 330 + 40 * rod_bend), tip], close=False), P("#3a2a20", stroke=6))
        if line_to:
            c.drawLine(*tip, *line_to, P("#dfefff", 220, stroke=2.5))
        return tip
    return None


def walker(c, x, y, s, t, ph=0.0):
    """dark figure walking upside down on the underside of the ice (feet up at y)."""
    c.save(); c.translate(x, y); c.rotate(180); c.scale(-1, 1)
    a = math.sin(t * 3 + ph)
    person(c, 0, -5.9 * s, s, light=1, rim="#5a7a96", body="#06131c", body_d="#030a10", pants="#06131c", shoe="#06131c", skin="#0b1a24", skin_d="#071219",
           hair="#03080c", hL=(-1.2, 3.2 - 0.3 * a), hR=(1.2, 3.2 + 0.3 * a), fL=(-0.4 + 0.5 * a, 5.75), fR=(0.4 - 0.5 * a, 5.75), legs=True, eyes="wide", pupil=0.4)
    c.restore()


# ================================================================ scenes
def sc0(c, tl, t):   # hook: under the ice, a shape glides beneath a lone figure
    WL = 1000
    cam = Cam(c); cam.fx, cam.fy = 540, 1150
    rise = 1 - eio(tl / 4.5)
    cam.z = 1.05 + 0.05 * eio(tl / 7); cam.y = 520 * rise + 6 * math.sin(t * 0.3)
    cam.push(0.35); sky(c, PAL, t, WL - 30, sun=(820, 300, 60), stars=True, moon=True); land(c, PAL, WL - 30, t, snow=True); cam.pop()
    cam.push(0.85)
    under(c, PAL, t, WL + 45)
    cx = 1500 - 2600 * tl / 6.5
    creature(c, cx, 1520, t, L=1500, col_top="#071c28", col_bot="#01070c", spots="#7fd6ff", eye=True, fog=(PAL["fog"], 110))
    depth_fog(c, PAL, 1250, H + 700, 120)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    person(c, 540, WL - 30 - 5.65 * 34, 34, light=-1, rim="#dfe8ff", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", hair="#3a2420", legs=True,
           hL=(-1.2, 3.0), hR=(1.2, 3.0), eyes="open")
    cam.pop()
    cam.push(0.85); submerge(c, PAL, WL + 45, 60); rays_and_motes(c, PAL, t, WL + 45, n=4, strength=18); cam.pop()
    snowfall(c, t, -100, WL - 30)


def sc1(c, tl, t):   # wide: tents far away, you drilling alone
    WL = 1180
    cam = Cam(c); cam.fx, cam.fy = 540, 1100
    cam.z = 1.0 + 0.12 * eio(tl / 8); cam.x = -30 + 60 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, PAL, t, WL - 30, sun=(250, 330, 70), stars=True, moon=True); land(c, PAL, WL - 30, t, snow=True); cam.pop()
    cam.push(0.6)
    under(c, PAL, t, WL + 45, reeds=False, floor=False)
    for i, (x, col) in enumerate(((700, "#c8503c"), (790, "#3a6ea8"), (880, "#d9a13a"), (960, "#5a9a6a"))):
        tent(c, x, WL - 30, 0.42, col, 0.85 + 0.15 * math.sin(t * 3 + i))
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    drill = tl < (ls(3) - SPAN[1][0]) + 1.6
    x = 330
    if drill:
        spin = t * 14
        person(c, x, WL - 30 - 5.65 * 56, 56, light=-1, rim="#dfe8ff", rim2="#ffb46b", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", shoe="#2a2630",
               hL=(0.6 + 0.25 * math.cos(spin), 3.0 + 0.15 * math.sin(spin)), hR=(1.4 - 0.25 * math.cos(spin), 3.1 - 0.15 * math.sin(spin)),
               fL=(-0.8, 5.65), fR=(0.6, 5.65), legs=True, hair="#3a2420", look=0.4, lean=6, eyes="open")
        c.drawLine(x + 70, WL - 30 - 5.65 * 56 + 3.0 * 56, x + 70, WL - 20, P("#9aa4b2", stroke=8))
        for i in range(8):
            u = (t * 2 + i / 8) % 1.0
            circle(c, x + 70 + 40 * math.cos(i * 2.4) * u, WL - 34 - 30 * u, 4, P("#ffffff", 220 * (1 - u)))
    else:
        tip = bucket_fisher(c, x, WL, t, look=0.6)
        oval(c, x + 290, WL - 29, 40, 9, P("#0a2a3a"))
        c.drawLine(*tip, x + 290, WL - 28, P("#dfefff", 220, stroke=2.5))
    cam.pop()
    cam.push(0.7); submerge(c, PAL, WL + 45, 60); cam.pop()
    snowfall(c, t, -100, WL - 30)


def sc2(c, tl, t):   # waiting; the line goes tight
    WL = 1000
    tight = eio((t - TIGHT) / 0.6)
    cam = Cam(c); cam.fx, cam.fy = 560, 1150
    cam.z = 1.04 + 0.1 * eio(tl / 8); cam.x = 4 * math.sin(t * 0.3); cam.y = 6 * math.sin(t * 0.35) + 120 * tight
    cam.push(0.35); sky(c, PAL, t, WL - 30, sun=(820, 300, 60), stars=True, moon=True); land(c, PAL, WL - 30, t, snow=True); cam.pop()
    cam.push(0.85)
    under(c, PAL, t, WL + 45)
    lure_y = 1380 + 380 * tight + 10 * math.sin(t * 8) * tight
    if tight > 0:
        c.save(); c.translate(720 + 8 * math.sin(t * 5), lure_y + 120)
        oval(c, 0, 80, 260, 160, P("#02080d"))
        c.restore()
    depth_fog(c, PAL, WL + 220, H + 300, 150)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    oval(c, 720, WL - 29, 42, 9, P("#0a2a3a"))
    tip = bucket_fisher(c, 430, WL, t, eyes="wide" if tight > 0.3 else "open", mouth="o" if tight > 0.5 else "none", look=0.8 * tight,
                        lean=4 * tight, rod_bend=tight * 0.9 + 0.05 * math.sin(t * 9) * tight, line_to=(720, WL - 28))
    cam.pop()
    cam.push(0.85)
    c.drawLine(720, WL + 45, 720 + 10 * math.sin(t * 1.3) * (1 - tight), lure_y, P("#dfefff", 200, stroke=2.5))
    oval(c, 720 + 10 * math.sin(t * 1.3) * (1 - tight), lure_y + 10, 9, 16, P("#ff6b5a"))
    submerge(c, PAL, WL + 45, 60); rays_and_motes(c, PAL, t, WL + 45, n=4, strength=18)
    cam.pop()
    snowfall(c, t, -100, WL - 30)


def sc3(c, tl, t):   # snap + bubbles
    WL = 1000
    sn = t - SNAP
    cam = Cam(c); cam.fx, cam.fy = 600, 1050
    cam.z = 1.12 + 0.06 * eio(tl / 5); cam.x = 4 * math.sin(t * 0.3)
    cam.y = 6 * math.sin(t * 0.35) + (10 * math.exp(-sn * 10) * math.sin(sn * 60) if sn > 0 else 0)
    cam.push(0.35); sky(c, PAL, t, WL - 30, sun=(820, 300, 60), stars=True, moon=True); land(c, PAL, WL - 30, t, snow=True); cam.pop()
    cam.push(0.85)
    under(c, PAL, t, WL + 45)
    bub = eio((t - ls(9)) / 0.6)
    for i in range(18):
        u = (t * 0.9 + i / 18) % 1.0
        circle(c, 720 + 40 * math.sin(i * 1.7 + t * 2), WL + 45 + 700 * (1 - u), 6 + 10 * (1 - u), P("#e6fdff", 200 * bub, stroke=2.5))
    depth_fog(c, PAL, WL + 220, H + 300, 150)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    oval(c, 720, WL - 29, 42 + 6 * bub, 9 + 2 * bub, P("#0a2a3a"))
    for i in range(int(10 * bub)):
        u = (t * 2.2 + i / 10) % 1.0
        circle(c, 720 + 30 * math.sin(i * 2.1), WL - 32 - 30 * u, 7 * (1 - u) + 2, P("#e6fdff", 230 * (1 - u)))
    fall = eio(sn / 0.25) * math.exp(-max(sn - 0.4, 0) * 1.5) if sn > 0 else 0
    bucket_fisher(c, 430, WL, t, eyes="wide", mouth="o", look=0.9, lean=-12 * fall, hy=-0.2 * fall, rod_bend=-0.4 * fall)
    cam.pop()
    cam.push(0.85); submerge(c, PAL, WL + 45, 60); rays_and_motes(c, PAL, t, WL + 45, n=4, strength=18); cam.pop()
    snowfall(c, t, -100, WL - 30)


def sc4(c, tl, t):   # the other tents go dark, one by one
    WL = 1180
    s0 = ls(10) + M["durs"][10] * 0.55
    cam = Cam(c); cam.fx, cam.fy = 820, 1100
    cam.z = 1.0 + 0.25 * eio(tl / 6); cam.x = 4 * math.sin(t * 0.3); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, PAL, t, WL - 30, sun=(250, 330, 70), stars=True, moon=True); land(c, PAL, WL - 30, t, snow=True); cam.pop()
    cam.push(0.6)
    under(c, PAL, t, WL + 45, reeds=False, floor=False)
    for i, (x, col) in enumerate(((700, "#c8503c"), (790, "#3a6ea8"), (880, "#d9a13a"), (960, "#5a9a6a"))):
        off = t > s0 + i * 0.55
        tent(c, x, WL - 30, 0.42, col, 0.0 if off else 0.9 + 0.1 * math.sin(t * 3 + i))
    cam.pop()
    cam.push(1.0); ice_slab(c, WL); cam.pop()
    cam.push(1.2)
    bx, by, s = 300, 1360, 92
    person(c, bx, by, s, light=-1, rim="#dfe8ff", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", legs=False, hair="#3a2420",
           hL=(-1.3, 3.0), hR=(1.3, 3.0), breath=0.02 * math.sin(t * 5))
    circle(c, bx, by, s * 1.04, P("#3a2420"))
    c.drawPath(smooth([(bx - 58 * s / 52, by - 10), (bx, by - 82 * s / 52), (bx + 58 * s / 52, by - 10)], k=0.35), P("#e04a5a"))
    circle(c, bx, by - 80 * s / 52, 14 * s / 52, P("#ffffff"))
    cam.pop()
    cam.push(0.7); submerge(c, PAL, WL + 45, 60); cam.pop()
    snowfall(c, t, -100, WL - 30)


def sc5(c, tl, t):   # figures walking upside down under the ice
    WL = 820
    cam = Cam(c); cam.fx, cam.fy = 540, 1000
    cam.z = 1.0 + 0.1 * eio(tl / 6); cam.x = 4 * math.sin(t * 0.3); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.35); sky(c, PAL, t, WL - 30, sun=(820, 260, 55), stars=True, moon=True); land(c, PAL, WL - 30, t, snow=True); cam.pop()
    cam.push(0.85)
    under(c, PAL, t, WL + 45)
    appear = eio((t - ls(12) - 0.4) / 1.2)
    for i, (x0, sc_, ph) in enumerate(((-120, 40, 0), (60, 46, 1.3), (1200, 44, 2.1), (1020, 38, 0.6), (-300, 36, 2.8), (1400, 42, 1.9))):
        dir_ = 1 if x0 < 540 else -1
        x = x0 + dir_ * (tl * 70)
        if appear > 0:
            c.saveLayerAlpha(None, int(255 * appear))
            walker(c, x, WL + 45, sc_, t, ph)
            c.restore()
    depth_fog(c, PAL, WL + 300, H + 300, 160)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    oval(c, 720, WL - 29, 42, 9, P("#0a2a3a"))
    bucket_fisher(c, 430, WL, t, eyes="wide", mouth="o", look=0.0, rod=False)
    cam.pop()
    cam.push(0.85); submerge(c, PAL, WL + 45, 55); rays_and_motes(c, PAL, t, WL + 45, n=4, strength=16); cam.pop()
    snowfall(c, t, -100, WL - 30)


def sc6(c, tl, t):   # the ice cracks in a perfect circle
    WL = 1000
    cr = eio((t - CRACK) / 1.6)
    cam = Cam(c); cam.fx, cam.fy = 430, 1000
    cam.z = 1.05 + 0.18 * eio(tl / 8); cam.x = 4 * math.sin(t * 0.3)
    cam.y = 6 * math.sin(t * 0.3) + (8 * math.exp(-(t - CRACK) * 6) * math.sin((t - CRACK) * 50) if t > CRACK else 0)
    cam.push(0.35); sky(c, PAL, t, WL - 30, sun=(820, 300, 60), stars=True, moon=True); land(c, PAL, WL - 30, t, snow=True); cam.pop()
    cam.push(0.85)
    under(c, PAL, t, WL + 45)
    for i, x in enumerate((180, 300, 560, 680)):
        walker(c, x, WL + 45, 42, t * 0.2, i)
    depth_fog(c, PAL, WL + 300, H + 300, 160)
    cam.pop()
    cam.push(1.0)
    ice_slab(c, WL)
    if cr > 0:
        n = 40
        pts = []
        for i in range(n + 1):
            a = 2 * math.pi * i / n * cr
            pts.append((430 + 300 * math.cos(a - math.pi / 2) * 1.0, WL - 10 + 26 * math.sin(a - math.pi / 2) + 4 * math.sin(i * 1.7)))
        c.drawPath(poly(pts, close=False), P("#ffffff", 240, stroke=4))
        c.drawPath(poly([(p[0], p[1] + 8) for p in pts], close=False), P("#5a8fb8", 200, stroke=3))
    bucket_fisher(c, 430, WL, t, eyes="wide", mouth="o", look=0.0, rod=False, hy=0.0)
    cam.pop()
    cam.push(0.85); submerge(c, PAL, WL + 45, 55); rays_and_motes(c, PAL, t, WL + 45, n=4, strength=16); cam.pop()
    snowfall(c, t, -100, WL - 30)


DRAW = {0: sc0, 1: sc1, 2: sc2, 3: sc3, 4: sc4, 5: sc5, 6: sc6}


def tag(c, t):
    f = font(30); f2 = font(24)
    rrect(c, 40, 70, 300, 160, 22, P("#030712", 150))
    c.drawString("PART", 62, 112, f, P("#ffffff")); c.drawString("1/3", 62 + f.measureText("PART "), 112, f, P(ACC))
    c.drawString(SERIES, 62, 144, f2, P("#e6f6ff", 220))


def card(c, t):
    u = t - CARD_T
    if u < 0:
        return
    a = eio(u / 0.4)
    rect(c, 0, 0, W, H, P("#010409", 150 * a))
    f = font(96); y0 = 640 - 30 * (1 - a)
    q1, q2 = QUESTION
    wq = f.measureText(q1 + " " + q2); x = W / 2 - wq / 2
    c.drawString(q1, x, y0, f, P("#ffffff", 255 * a)); c.drawString(q2, x + f.measureText(q1 + " "), y0, f, P(ACC, 255 * a))
    for i, (k, txt) in enumerate(CHOICES):
        b = eio((u - 0.25 - i * 0.15) / 0.35)
        yy = 760 + i * 150
        rrect(c, 120, yy, W - 120, yy + 116, 58, P("#0b1a33", 230 * b)); rrect(c, 120, yy, W - 120, yy + 116, 58, P(ACC, 200 * b, stroke=4))
        circle(c, 188, yy + 58, 38, P(ACC, 255 * b))
        fk = font(48); c.drawString(k, 188 - fk.measureText(k) / 2, yy + 75, fk, P("#06101f", 255 * b))
        ft = font(46); c.drawString(txt, 250, yy + 74, ft, P("#ffffff", 255 * b))
    b = eio((u - 0.7) / 0.4)
    f3 = font(66); s1 = "COMMENT A OR B"; c.drawString(s1, W / 2 - f3.measureText(s1) / 2, 1150, f3, P("#ffffff", 255 * b))
    f4 = font(32); s2 = "TOP COMMENT DECIDES PART 2"; c.drawString(s2, W / 2 - f4.measureText(s2) / 2, 1210, f4, P(ACC, 230 * b))


def draw(c, t):
    XF = 0.5
    cur = max(k for k in ORDER if SPAN[k][0] <= t)
    DRAW[cur](c, t - SPAN[cur][0], t)
    j = ORDER.index(cur)
    if j > 0:
        prv = ORDER[j - 1]; u = (t - SPAN[cur][0]) / XF
        if u < 1:
            c.saveLayerAlpha(None, int(255 * (1 - eio(u))))
            DRAW[prv](c, t - SPAN[prv][0], t)
            c.restore()
    vignette(c, 0.5)
    if t < CARD_T:
        captions(c, WORDS, t, ACC, y=1560 if t < SPAN[1][0] else (470 if t < SPAN[2][0] else 330))
    tag(c, t)
    card(c, t)


def sfx(fx, sr, rng):
    N = len(fx); x = np.arange(N) / sr
    fx += sosfilt(butter(2, [300, 1400], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * 0.018 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.1 * x))
    a, b = SPAN[1]
    n = int(min(2.5, b - a) * sr); xx = np.arange(n) / sr
    add(fx, sosfilt(butter(2, [200, 1500], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * xx)), a + 0.3, sr, 0.05)
    n = int(1.6 * sr); xx = np.arange(n) / sr
    add(fx, np.sin(2 * np.pi * (700 + 500 * xx) * xx) * np.minimum(1, xx * 3) * np.exp(-xx * 1.5), TIGHT, sr, 0.025)
    n = int(0.25 * sr); xx = np.arange(n) / sr
    add(fx, sosfilt(butter(2, [1500, 7000], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * np.exp(-xx * 25), SNAP, sr, 0.25)
    for i in range(30):
        n = int(0.06 * sr); xx = np.arange(n) / sr
        add(fx, np.sin(2 * np.pi * (300 + 600 * xx * 10) * xx) * np.exp(-xx * 40), ls(9) + 0.2 + i * 0.12 + rng.uniform(0, 0.08), sr, 0.06)
    for k in range(4):
        n = int(0.8 * sr); xx = np.arange(n) / sr
        add(fx, np.sin(2 * np.pi * 70 * xx) * np.exp(-xx * 4), ls(10) + M["durs"][10] * 0.55 + k * 0.55, sr, 0.05)
    n = int(2.2 * sr); xx = np.arange(n) / sr
    add(fx, sosfilt(butter(2, [800, 5000], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * (rng.random(n) > 0.85) * np.exp(-xx * 1.4), CRACK, sr, 0.18)
    n = int(1.2 * sr); xx = np.arange(n) / sr
    add(fx, np.sin(2 * np.pi * 50 * xx) * np.exp(-xx * 2.5), CRACK, sr, 0.25)
    L_ = N - int(ls(12) * sr); xx = np.arange(L_) / sr
    add(fx, (np.sin(2 * np.pi * 46 * xx) + 0.5 * np.sin(2 * np.pi * 69 * xx)) * np.minimum(1, xx / 1.5), ls(12), sr, 0.08)


def mix():
    sr = M["sr"]; N = int(TOTAL * sr)
    v = np.zeros(N, np.float32)
    for i, t0 in enumerate(starts):
        s, _ = sf.read(f"{OUT}/line{i:02d}.wav"); s = s.astype(np.float32)
        i0 = int(t0 * sr); v[i0:i0 + len(s)] += s[:N - i0]
    v = v / max(np.abs(v).max(), 1e-6) * 0.85
    fx = np.zeros(N, np.float32); sfx(fx, sr, np.random.default_rng(1))
    m = v + fx; m /= max(np.abs(m).max(), 1e-6) / 0.92
    sf.write(f"{OUT}/mix.wav", m, sr)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "info":
        print(round(TOTAL, 2), {k: (round(a, 2), round(b, 2)) for k, (a, b) in SPAN.items()})
    elif cmd == "frames":
        print(int(round(TOTAL * FPS)))
    elif cmd == "mix":
        mix()
    elif cmd == "part":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        surf = skia.Surface(W, H); c = surf.getCanvas()
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", f"{OUT}/part_{a}.mp4"], stdin=subprocess.PIPE)
        for i in range(a, b):
            c.clear(skia.ColorBLACK); draw(c, i / FPS)
            pr.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        pr.stdin.close(); pr.wait(); print("part done", a, b)
    else:
        render("ti", draw, TOTAL, OUT, None, [float(x) for x in cmd.split(",")])
