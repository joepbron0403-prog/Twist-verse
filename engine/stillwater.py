"""STILL WATER - Part 1. Locked 'midnight swim' house style: night split-view lake, V3 voice (af_heart 60 + af_nicole 40)."""
import sys, os, math, random, json
import numpy as np
import soundfile as sf
from kz import *
from lakekit import *
from scipy.signal import butter, sosfilt

OUT = "/home/claude/kz/stillwater"
os.makedirs(OUT, exist_ok=True)
PAL = PALS["night"]
ACC = PAL["acc"]
FRIEND = "friend"

LINES = [
    (0, "Blackwood Lake has one rule.", "BLACKWOOD LAKE HAS ONE RULE."),
    (0, "Never swim after midnight.", "NEVER SWIM AFTER MIDNIGHT."),
    (1, "But your friends dared you. Swim out to the raft, and back. Easy.", "BUT YOUR FRIENDS DARED YOU. SWIM OUT TO THE RAFT, AND BACK. EASY."),
    (1, "It's four minutes past twelve.", "IT'S FOUR MINUTES PAST TWELVE."),
    (1, "Your friends cheer from the campfire as you wade in.", "YOUR FRIENDS CHEER FROM THE CAMPFIRE AS YOU WADE IN."),
    (2, "The water is warm. Too warm.", "THE WATER IS WARM. TOO WARM."),
    (2, "Halfway out, the cheering stops. All you hear is your own breathing.", "HALFWAY OUT, THE CHEERING STOPS. ALL YOU HEAR IS YOUR OWN BREATHING."),
    (2, "And every time you kick, something brushes against your feet.", "AND EVERY TIME YOU KICK, SOMETHING BRUSHES AGAINST YOUR FEET."),
    (3, "You pull yourself onto the raft, and look back at the shore.", "YOU PULL YOURSELF ONTO THE RAFT, AND LOOK BACK AT THE SHORE."),
    (4, "The campfire is out. Your friends are gone.", "THE CAMPFIRE IS OUT. YOUR FRIENDS ARE GONE."),
    (4, "Not a sound. Not a single light.", "NOT A SOUND. NOT A SINGLE LIGHT."),
    (5, "Then the raft tilts. Slowly. Like someone grabbed the other side.", "THEN THE RAFT TILTS. SLOWLY. LIKE SOMEONE GRABBED THE OTHER SIDE."),
    (5, "There's no one there.", "THERE'S NO ONE THERE."),
    (6, "Three knocks. From underneath the boards.", "THREE KNOCKS. FROM UNDERNEATH THE BOARDS."),
    (6, "Slow. Patient. Like it already knows you're there.", "SLOW. PATIENT. LIKE IT ALREADY KNOWS YOU'RE THERE."),
    (7, "Then a flashlight on the shore. Someone is screaming your name.", "THEN A FLASHLIGHT ON THE SHORE. SOMEONE IS SCREAMING YOUR NAME."),
    (7, "Swim back! Now! Before it wakes up!", "\"SWIM BACK! NOW! BEFORE IT WAKES UP!\"", FRIEND),
    (8, "But between you and the shore, two eyes open in the dark.", "BUT BETWEEN YOU AND THE SHORE, TWO EYES OPEN IN THE DARK."),
    (8, "Swim for the shore, or stay on the raft?", "SWIM FOR THE SHORE, OR STAY ON THE RAFT?"),
]
QUESTION = ("SWIM OR", "STAY?")
CHOICES = [("A", "SWIM FOR THE SHORE"), ("B", "STAY ON THE RAFT")]
CARD = 6.0


# ================================================================ voice + timeline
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
        friend = len(L_) > 3 and L_[3] == FRIEND
        s, sr = K.create(L_[1], voice="am_liam" if friend else narr, speed=1.12 if friend else v["speed"], lang="en-us")
        s = np.asarray(s, np.float32)
        if friend:   # distant shout across the water: thin it out, add a slap-back echo off the lake
            s = sosfilt(butter(2, [350, 3400], "bandpass", fs=sr, output="sos"), s) * 1.6
            out = np.zeros(len(s) + int(0.9 * sr), np.float32)
            out[:len(s)] += s
            for d, g in ((0.21, 0.35), (0.43, 0.18), (0.68, 0.08)):
                out[int(d * sr):int(d * sr) + len(s)] += s * g
            s = out * 0.75
        else:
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
        d = M["durs"][i] * (0.8 if len(L_) > 3 else 1.0) * x / sum(wt)
        WORDS.append((w, acc, acc + d)); acc += d


def ls(i):
    return starts[i]


# ================================================================ props
def swimmer(c, x, y, s, t, speed=1.0, look=0.0, eyes="open", mouth="none"):
    c.save(); c.translate(x, y); c.rotate(78)
    ph = t * 3.2 * speed
    def hand(p, side):
        a = p * 2 * math.pi
        return (side * (0.95 + 0.35 * math.cos(a)), 0.3 - 2.6 * math.cos(a))
    fl = math.sin(t * 9 * speed)
    person(c, 0, 0, s, light=1, rim="#bcd6ff", rim2="#7fe3ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", shoe="#f0c8a8",
           hL=hand(ph % 1, -1), hR=hand((ph + 0.5) % 1, 1), fL=(-0.35 + 0.3 * fl, 5.7), fR=(0.35 - 0.3 * fl, 5.7), legs=True,
           long_hair=True, hair="#1c1426", look=look, eyes=eyes, mouth=mouth)
    c.restore()


def splash(c, x, y, t, k=1.0):
    for i in range(7):
        u = (t * 1.6 + i / 7) % 1.0
        a = -math.pi / 2 + (i - 3) * 0.35
        r = 60 * u * k
        circle(c, x + math.cos(a) * r, y + math.sin(a) * r + 90 * u * u * k, 5 * (1 - u) + 1, P("#e8f2ff", 200 * (1 - u)))


def raft(c, x, y, sc=1.0, tilt=0.0, jolt=0.0):
    c.save(); c.translate(x, y + jolt); c.rotate(tilt); c.scale(sc, sc)
    for bx in (-120, 120):
        oval(c, bx, 40, 70, 46, P("#2b3540")); oval(c, bx - 10, 30, 50, 22, P("#3d4b58"))
    c.drawPath(smooth([(0, 70), (6, 220), (-4, 420), (8, 620)], close=False), P("#20262c", stroke=7))
    rrect(c, -230, -36, 230, 4, 6, P("#8a6040"))
    for xx in range(-230, 231, 46):
        c.drawLine(xx, -36, xx, 4, P("#6a4630", stroke=3))
    rect(c, -232, -40, 232, -32, P("#a9784f"))
    c.restore()


def shore(c, WL, t, fire=1.0, friends=1.0, scale=1.0, x0=0, window=1.0, flashlight=0.0):
    c.save(); c.translate(x0, WL); c.scale(scale, scale)
    c.drawPath(smooth([(-400, 6), (-300, -80), (-40, -110), (300, -70), (560, -20), (640, 8)], close=False), P("#0a1428"))
    c.drawPath(poly([(-400, 8), (-400, -60), (-300, -80), (-40, -110), (300, -70), (560, -20), (640, 8)]), P("#0a1428"))
    r = random.Random(4)
    for i in range(14):
        x = r.uniform(-380, 520); h = r.uniform(120, 220)
        base = -70 - 30 * math.sin((x + 300) / 300)
        c.drawPath(poly([(x - h * 0.27, base + 10), (x, base - h), (x + h * 0.27, base + 10)]), P("#060d1e"))
    # cabin
    c.drawPath(poly([(60, -95), (60, -200), (130, -260), (200, -200), (200, -95)]), P("#12203a"))
    rect(c, 110, -170, 150, -135, P("#ffcf7a", 255 * window))
    if window > 0:
        glow(c, 130, -152, 90, "#ffb35a", 90 * window)
    # campfire
    fx = 330
    if fire > 0:
        fl = 0.8 + 0.2 * math.sin(t * 17) * math.sin(t * 6.3)
        glow(c, fx, -80, 220 * fl, "#ff9a3c", 160 * fire)
        c.drawPath(smooth([(fx - 26, -62), (fx - 8, -120 - 20 * fl), (fx + 4, -96), (fx + 16, -135 - 15 * fl), (fx + 28, -62)], k=0.4), P("#ffb347", 255 * fire))
        c.drawPath(smooth([(fx - 12, -62), (fx, -100 - 10 * fl), (fx + 14, -62)], k=0.4), P("#fff0a8", 255 * fire))
        for i in range(6):
            u = (t * 0.7 + i / 6) % 1.0
            circle(c, fx + 20 * math.sin(i * 2 + t * 2), -110 - 160 * u, 3 * (1 - u) + 0.5, P("#ffd27a", 220 * (1 - u) * fire))
        # reflection on the water
        for i in range(6):
            rrect(c, fx - 40 + 6 * math.sin(t * 3 + i), 14 + i * 14, fx + 40 - 6 * math.sin(t * 2 + i), 18 + i * 14, 2, P("#ffb347", (110 - i * 16) * fire))
    else:
        for i in range(4):
            u = (t * 0.25 + i / 4) % 1.0
            circle(c, fx + 30 * math.sin(u * 5 + i), -70 - 220 * u, 14 + 30 * u, P("#8090a8", 60 * (1 - u)))
        oval(c, fx, -66, 28, 7, P("#2a2020"))
    rrect(c, fx - 34, -70, fx + 34, -58, 5, P("#3a2418"))
    if friends > 0:
        for i, dx in enumerate((-80, 70, 140)):
            person(c, fx + dx, -112 + (6 if i == 1 else 0), 13, light=-1 if dx > 0 else 1, rim="#ffb347", body=["#3fa38f", "#5c8dd6", "#d65a4a"][i],
                   body_d="#1c2436", hair="#1a1420", legs=True, look=-0.5 if dx > 0 else 0.5, hR=(1.3, 1.2 + 0.6 * math.sin(t * 3 + i)) if i == 2 else (1.2, 3.0))
    if flashlight > 0:
        a = math.radians(-160 + 25 * math.sin(t * 2.6))
        bx, by = 240, -120
        c.drawPath(poly([(bx, by), (bx + 900 * math.cos(a - 0.12), by + 900 * math.sin(a - 0.12) * -1), (bx + 900 * math.cos(a + 0.12), by + 900 * math.sin(a + 0.12) * -1)]),
                   P(shader=rad(bx, by, 900, [(0, "#fff3c9", 150 * flashlight), (1, "#fff3c9", 0)]), blend="plus"))
        person(c, bx - 6, by - 62, 14, light=1, rim="#fff3c9", body="#3fa38f", body_d="#1c2436", hair="#1a1420", legs=True, hR=(1.6, 1.4), hL=(-1.4, 0.4 + 0.5 * math.sin(t * 9)))
        glow(c, bx + 18, by - 40, 50, "#fff3c9", 220 * flashlight)
    c.restore()


def back_head(c, x, y, s, hair="#1c1426"):
    circle(c, x, y, s * 1.04, P(hair))
    c.drawPath(smooth([(x - s * 1.08, y), (x - s * 1.15, y + s * 1.2), (x - s * 0.7, y + s * 1.6), (x + s * 0.7, y + s * 1.6), (x + s * 1.15, y + s * 1.2), (x + s * 1.08, y)]), P(hair))


def deep_eyes(c, cx, hy, t, op, w=320, size=1.0):
    oval(c, cx, hy + 60 * size, 560 * size, 260 * size, P("#010509"))
    for ex in (cx - w / 2, cx + w / 2):
        if op <= 0.01:
            continue
        glow(c, ex, hy, 170 * size * op, "#d8fff1", 160 * op)
        oval(c, ex, hy, 62 * size, 40 * size * op + 0.5, P("#e8fff6"))
        oval(c, ex + 6, hy, 9 * size, 34 * size * op + 0.5, P("#03100c"))


def pale_hand(c, x, y, ang, sc=1.0, a=255):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.drawLine(0, 0, 0, 220, P("#c9dad6", a, stroke=34))
    rrect(c, -30, -50, 30, 10, 22, P("#d7e6e2", a))
    for i in range(4):
        rrect(c, -28 + i * 15, -96, -16 + i * 15, -40, 7, P("#d7e6e2", a))
    rrect(c, 26, -46, 52, -30, 8, P("#d7e6e2", a))
    c.restore()


# ================================================================ scenes  (tl = time since scene start)
def sc0(c, tl, t):   # hook: camera rises from the deep to the swimmer
    WL = 880
    cam = Cam(c); cam.fx, cam.fy = 540, 1100
    rise = 1 - eio(tl / 3.6)
    cam.z = 1.06 + 0.05 * eio(tl / 6); cam.y = 760 * rise + 6 * math.sin(t * 0.3); cam.x = 8 * math.sin(t * 0.4)
    cam.push(0.35); sky(c, PAL, t, WL, sun=(780, 330, 70), stars=True, moon=True); land(c, PAL, WL, t); cam.pop()
    cam.push(0.85)
    under(c, PAL, t, WL, reeds=False)
    op = 0.55 * (1 - eio((tl - 0.6) / 0.8))
    deep_eyes(c, 540, 1760, t, op)
    depth_fog(c, PAL, 1250, H + 900, 110)
    cam.pop()
    cam.push(1.0)
    kick = math.sin(t * 2.4)
    person(c, 540, WL - 42 + 10 * math.sin(t * 1.4), 58, light=1, rim="#bcd6ff", rim2="#7fe3ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", shoe="#f0c8a8",
           hL=(-2.4 + 0.3 * math.sin(t * 2), 1.7 + 0.2 * math.cos(t * 2)), hR=(2.4 - 0.3 * math.sin(t * 2), 1.7 + 0.2 * math.cos(t * 2)),
           fL=(-0.7 + 0.25 * kick, 5.5 - 0.3 * kick), fR=(0.7 - 0.25 * kick, 5.5 + 0.3 * kick), legs=True, long_hair=True, hair="#1c1426",
           eyes="open", mouth="none", blink=(t % 2.6) < 0.12, look=-0.3 + 0.3 * math.sin(t * 0.7))
    cam.pop()
    cam.push(0.85)
    submerge(c, PAL, WL + 3, 85); rays_and_motes(c, PAL, t, WL, n=4, strength=26); surface(c, PAL, t, WL, disturb=0.4, cx=540)
    ripple_rings(c, 540, WL + 2, t, 0.3, col="#cfe0ff"); ripple_rings(c, 540, WL + 2, t, 2.6, col="#cfe0ff")
    cam.pop()


def sc1(c, tl, t):   # the dare: shore with campfire, raft far out
    WL = 1230
    cam = Cam(c); cam.fx, cam.fy = 700, 1150
    cam.z = 1.0 + 0.1 * eio(tl / 6); cam.x = -40 + 80 * eio(tl / 6); cam.y = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, PAL, t, WL, sun=(250, 380, 80), stars=True, moon=True); land(c, PAL, WL - 40, t, trees=False); cam.pop()
    cam.push(0.7)
    under(c, PAL, t, WL, reeds=False, floor=False)
    for i in range(7):   # moon path on the water
        rrect(c, 250 - 70 + i * 8, WL + 10 + i * 14, 250 + 70 - i * 8, WL + 14 + i * 14, 2, P("#dfe8ff", 110 - i * 14))
    raft(c, 860, WL + 2, 0.32, 1.5 * math.sin(t))
    cam.pop()
    cam.push(0.9)
    shore(c, WL, t, scale=1.0, x0=40)
    cam.pop()
    cam.push(0.7)
    submerge(c, PAL, WL + 3, 70); surface(c, PAL, t, WL)
    cam.pop()
    # clock chip: 12:04
    if tl > (ls(3) - SPAN[1][0]) - 0.2:
        a = eio((tl - (ls(3) - SPAN[1][0]) + 0.2) / 0.3)
        f = font(64)
        rrect(c, 540 - 150, 700 - 60, 540 + 150, 700 + 30, 26, P("#060b1c", 200 * a))
        txt = "12:04 AM"; c.drawString(txt, 540 - f.measureText(txt) / 2, 692, f, P(ACC, 255 * a))


def sc2(c, tl, t):   # swimming out; something brushes your feet
    WL = 900
    dur = SPAN[2][1] - SPAN[2][0]
    brush = ls(7) - SPAN[2][0] + M["durs"][7] * 0.55
    cam = Cam(c); cam.fx, cam.fy = 540, 1000
    cam.z = 1.05 + 0.08 * eio(tl / dur); cam.y = 8 * math.sin(t * 0.5) + 80 * eio((tl - brush + 0.8) / 1.5); cam.x = 0
    scroll = tl * 120
    cam.push(0.3); sky(c, PAL, t, WL, sun=(800 - scroll * 0.05, 330, 70), stars=True, moon=True); c.save(); c.translate(-scroll * 0.15, 0); land(c, PAL, WL, t); c.restore(); cam.pop()
    cam.push(0.85)
    c.save(); c.translate(-(scroll % 300), 0); under(c, PAL, t, WL, reeds=True); c.restore()
    if tl > brush - 1.2:
        cx = 1500 - 2600 * (tl - brush + 1.2) / 2.6
        creature(c, cx, 1300, t, L=1700, col_top="#06182a", col_bot="#01070f", spots="#3fd0ff", eye=False, fog=(PAL["fog"], 120))
    depth_fog(c, PAL, 1150, H + 200, 130)
    cam.pop()
    cam.push(1.0)
    startled = tl > brush
    swimmer(c, 470, WL + 18, 52, t, speed=1.0 if not startled else 1.6, look=0.6, eyes="wide" if startled else "open", mouth="o" if startled else "none")
    splash(c, 600, WL - 4, t, 0.8)
    cam.pop()
    cam.push(0.85)
    submerge(c, PAL, WL + 3, 85); rays_and_motes(c, PAL, t, WL, n=4, strength=24); surface(c, PAL, t, WL, disturb=0.8, cx=470)
    cam.pop()


def sc3(c, tl, t):   # climbing onto the raft
    WL = 960
    cam = Cam(c); cam.fx, cam.fy = 560, 950
    cam.z = 1.0 + 0.08 * eio(tl / 4); cam.y = 6 * math.sin(t * 0.4); cam.x = 6 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, PAL, t, WL, sun=(820, 330, 70), stars=True, moon=True); land(c, PAL, WL, t); cam.pop()
    cam.push(0.85); under(c, PAL, t, WL, reeds=False); depth_fog(c, PAL, 1250, H + 200, 120); cam.pop()
    cam.push(1.0)
    up = eio((tl - 0.4) / 1.8)
    raft(c, 560, WL - 2, 1.4, 1.2 * math.sin(t * 1.2))
    look = 1.0 * eio((tl - 2.4) / 0.6) * -1
    person(c, 520, WL - 120 - 300 * up + 120, 56, light=1, rim="#bcd6ff", rim2="#7fe3ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", shoe="#f0c8a8",
           hL=(-1.6, 2.0 + 1.2 * up), hR=(1.6, 2.0 + 1.2 * up), fL=(-0.6, 5.6), fR=(0.6, 5.6), legs=up > 0.6, long_hair=True, hair="#1c1426",
           eyes="open", mouth="none", look=look, breath=0.02 * math.sin(t * 6), blink=(t % 2.4) < 0.12)
    for i in range(6):   # dripping
        u = (t * 1.2 + i / 6) % 1.0
        circle(c, 480 + i * 14, WL - 80 + 150 * u, 3.5, P("#cfe6ff", 200 * (1 - u)))
    cam.pop()
    cam.push(0.85); submerge(c, PAL, WL + 3, 85); rays_and_motes(c, PAL, t, WL, n=4, strength=22); surface(c, PAL, t, WL, disturb=0.6 * (1 - up), cx=520); cam.pop()


def sc4(c, tl, t, flashlight=0.0, shore_sc=0.72, shore_x=110):   # looking back at a dark shore (back view)
    WL = 1130
    cam = Cam(c); cam.fx, cam.fy = 380, 1050
    cam.z = 1.0 + 0.14 * eio(tl / 5); cam.x = 4 * math.sin(t * 0.3); cam.y = 6 * math.sin(t * 0.35)
    cam.push(0.25); sky(c, PAL, t, WL, sun=(860, 300, 64), stars=True, moon=True); land(c, PAL, WL - 30, t, trees=False); cam.pop()
    cam.push(0.6)
    under(c, PAL, t, WL, reeds=False, floor=False)
    shore(c, WL, t, fire=0.0, friends=0.0, scale=shore_sc, x0=shore_x, window=0.0, flashlight=flashlight)
    rrect(c, -200, WL - 160, W + 200, WL - 60, 50, P("#a9b8d8", 26, blur=18))
    cam.pop()
    cam.push(0.7); submerge(c, PAL, WL + 3, 85); surface(c, PAL, t, WL); cam.pop()
    cam.push(1.15)
    raft(c, 640, 1720, 2.2, 0.8 * math.sin(t * 1.1))
    bx, by, s = 640, 1330, 92
    person(c, bx, by, s, light=-1, rim="#bcd6ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", legs=False, long_hair=True, hair="#1c1426",
           hL=(-1.3, 3.0), hR=(1.3, 3.0), breath=0.02 * math.sin(t * 5))
    back_head(c, bx, by, s)
    cam.pop()


def sc5(c, tl, t, knocks=False):   # the raft tilts / knocks from underneath
    WL = 1020
    s0 = SPAN[6][0] if knocks else SPAN[5][0]
    KN = [ls(13) - 0.1 + d for d in (0.0, 0.32, 0.64)]
    tilt_t = ls(11) + M["durs"][11] * 0.2
    tilt = -7 * eio((t - tilt_t) / 2.2) if not knocks else -7 + 7 * eio(tl / 1.0)
    jolt = sum(-14 * math.exp(-(t - k) * 14) * math.cos((t - k) * 40) for k in KN if t > k) if knocks else 0.0
    cam = Cam(c); cam.fx, cam.fy = 560, 1000 if not knocks else 1220
    cam.z = 1.04 + 0.1 * eio(tl / 4); cam.y = 6 * math.sin(t * 0.4) + jolt * 0.5 + (120 * eio(tl / 2.5) if knocks else 0); cam.x = 5 * math.sin(t * 0.3)
    cam.push(0.3); sky(c, PAL, t, WL, sun=(860, 300, 64), stars=True, moon=True); land(c, PAL, WL, t); cam.pop()
    cam.push(0.85)
    under(c, PAL, t, WL, reeds=False)
    if not knocks:
        g = eio((t - tilt_t + 0.6) / 1.2)
        if g > 0:
            pale_hand(c, 880, WL + 160 - 70 * g, -20, 1.0, 255 * g)
    else:
        q = eio(tl / 1.2)
        fy = WL + 260 - 160 * q
        circle(c, 560, fy, 78, P("#c9dad6"))
        for ex in (-28, 28):
            oval(c, 560 + ex, fy - 6, 11, 15, P("#020608"))
        c.drawPath(smooth([(530, fy + 34), (560, fy + 44), (590, fy + 34)], close=False), P("#020608", stroke=5))
        c.drawPath(smooth([(490, fy - 40), (500, fy + 110), (470, fy + 220)], close=False), P("#0e1a1e", 220, stroke=26))
        c.drawPath(smooth([(630, fy - 40), (620, fy + 110), (650, fy + 220)], close=False), P("#0e1a1e", 220, stroke=26))
    depth_fog(c, PAL, WL + 280, H + 200, 140)
    cam.pop()
    cam.push(1.0)
    c.save(); c.translate(560, WL - 2 + jolt); c.rotate(tilt); c.translate(-560, -(WL - 2))
    raft(c, 560, WL - 2, 1.6, 0)
    sc = t - (KN[0] if knocks else tilt_t)
    look = (0.9 * eio(sc / 0.5)) if not knocks else 0.0
    person(c, 470, WL - 70 - 3.25 * 52 + 30, 52, light=1, rim="#bcd6ff", rim2="#7fe3ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", shoe="#f0c8a8",
           hL=(-1.5, 3.3), hR=(1.5, 3.3), fL=(-1.0, 4.9), fR=(1.0, 4.9), legs=True, long_hair=True, hair="#1c1426",
           eyes="wide" if sc > 0 else "open", mouth="o" if sc > 0.3 else "none", look=look, tilt=(14 * eio(tl / 0.8) if knocks else 0),
           hy=(-0.25 * math.exp(-(t - KN[0]) * 7) if knocks and t > KN[0] else 0), breath=0.02 * math.sin(t * 7))
    c.restore()
    cam.pop()
    cam.push(0.85)
    submerge(c, PAL, WL + 3, 85); rays_and_motes(c, PAL, t, WL, n=4, strength=22); surface(c, PAL, t, WL, disturb=0.5, cx=880 if not knocks else 560)
    if knocks:
        for k in KN:
            a = t - k
            if 0 < a < 0.9:
                oval(c, 560, WL + 2, 60 + 380 * eio(a / 0.9), 10 + 40 * eio(a / 0.9), P("#ffffff", 160 * (1 - a / 0.9), stroke=5))
    cam.pop()


def sc8(c, tl, t):   # eyes open between you and the shore
    WL = 860
    eye_t = ls(17) + M["durs"][17] * 0.55
    cam = Cam(c); cam.fx, cam.fy = 540, 1150
    cam.z = 1.0 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3) + 160 * eio((t - eye_t) / 3); cam.x = 4 * math.sin(t * 0.25)
    cam.push(0.3); sky(c, PAL, t, WL, sun=(860, 280, 60), stars=True, moon=True); land(c, PAL, WL - 20, t, trees=False); cam.pop()
    cam.push(0.7)
    under(c, PAL, t, WL, reeds=False)
    op = eio((t - eye_t) / 0.9)
    deep_eyes(c, 470, 1640 - 80 * eio((t - eye_t) / 4), t, op, w=330, size=1.05)
    if op > 0:
        rect(c, -300, WL - 4, W + 300, WL + 60, P(shader=lin(0, WL - 4, 0, WL + 60, [(0, "#b9fff0", 70 * op), (1, "#b9fff0", 0)]), blend="plus"))
    depth_fog(c, PAL, 1300, H + 300, 80)
    shore(c, WL, t, fire=0.0, friends=0.0, scale=0.55, x0=-30, window=0.0)
    cam.pop()
    cam.push(1.0)
    raft(c, 860, WL - 2, 0.9, 1.3 * math.sin(t))
    person(c, 830, WL - 40 - 3.25 * 30, 30, light=-1, rim="#bcd6ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", legs=True, long_hair=True, hair="#1c1426",
           eyes="wide", mouth="o", look=-1.0, hL=(-1.3, 2.4), hR=(1.3, 2.4), fL=(-0.8, 5.0), fR=(0.8, 5.0))
    cam.pop()
    cam.push(0.7); submerge(c, PAL, WL + 3, 80); rays_and_motes(c, PAL, t, WL, n=4, strength=20); surface(c, PAL, t, WL); cam.pop()


DRAW = {0: sc0, 1: sc1, 2: sc2, 3: sc3, 4: lambda c, tl, t: sc4(c, tl, t, 0.0), 5: lambda c, tl, t: sc5(c, tl, t, False),
        6: lambda c, tl, t: sc5(c, tl, t, True), 7: lambda c, tl, t: sc4(c, tl, t, eio(tl / 0.5), 1.05, 60), 8: sc8}


# ================================================================ overlays
def tag(c, t):
    f = font(30); f2 = font(24)
    rrect(c, 40, 70, 330, 160, 22, P("#030712", 150))
    c.drawString("PART", 62, 112, f, P("#ffffff")); c.drawString("1/3", 62 + f.measureText("PART "), 112, f, P(ACC))
    c.drawString("STILL WATER", 62, 144, f2, P("#cfe0ff", 220))


def card(c, t):
    u = t - CARD_T
    if u < 0:
        return
    a = eio(u / 0.4)
    rect(c, 0, 0, W, H, P("#010409", 150 * a))
    f = font(96); y0 = 640 - 30 * (1 - a)
    q1, q2 = QUESTION
    wq = f.measureText(q1 + " " + q2)
    x = W / 2 - wq / 2
    c.drawString(q1, x, y0, f, P("#ffffff", 255 * a)); c.drawString(q2, x + f.measureText(q1 + " "), y0, f, P(ACC, 255 * a))
    for i, (k, txt) in enumerate(CHOICES):
        b = eio((u - 0.25 - i * 0.15) / 0.35)
        yy = 760 + i * 150
        rrect(c, 120, yy, W - 120, yy + 116, 58, P("#0b1a33", 230 * b))
        rrect(c, 120, yy, W - 120, yy + 116, 58, P(ACC, 200 * b, stroke=4))
        circle(c, 188, yy + 58, 38, P(ACC, 255 * b))
        fk = font(48); c.drawString(k, 188 - fk.measureText(k) / 2, yy + 75, fk, P("#06101f", 255 * b))
        ft = font(46); c.drawString(txt, 250, yy + 74, ft, P("#ffffff", 255 * b))
    b = eio((u - 0.7) / 0.4)
    f3 = font(66); s1 = "COMMENT A OR B"
    c.drawString(s1, W / 2 - f3.measureText(s1) / 2, 1150, f3, P("#ffffff", 255 * b))
    f4 = font(32); s2 = "TOP COMMENT DECIDES PART 2"
    c.drawString(s2, W / 2 - f4.measureText(s2) / 2, 1210, f4, P(ACC, 230 * b))


def draw(c, t):
    XF = 0.5
    cur = max(k for k in ORDER if SPAN[k][0] <= t) if t >= 0 else 0
    DRAW[cur](c, t - SPAN[cur][0], t)
    j = ORDER.index(cur)
    if j + 1 < len(ORDER):
        nxt = ORDER[j + 1]
        tb = SPAN[nxt][0]
        if t > tb - XF:
            pass
    if j > 0:
        prv = ORDER[j - 1]
        u = (t - SPAN[cur][0]) / XF
        if u < 1:
            c.saveLayerAlpha(None, int(255 * (1 - eio(u))))
            DRAW[prv](c, t - SPAN[prv][0], t)
            c.restore()
    vignette(c, 0.5)
    if t < CARD_T:
        captions(c, WORDS, t, ACC, y=1560 if t < SPAN[1][0] else 470)
    tag(c, t)
    card(c, t)


def sfx(fx, sr, rng):
    N = len(fx); x = np.arange(N) / sr
    lap = sosfilt(butter(2, [200, 900], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * x)) ** 2
    fx += lap * 0.05
    a, b = SPAN[1]   # campfire crackle
    for _ in range(int((b - a) * 14)):
        n = int(0.01 * sr)
        add(fx, rng.normal(0, 1, n) * np.exp(-np.arange(n) / sr * 400), rng.uniform(a, b), sr, 0.05)
    a, b = SPAN[2]   # swim strokes
    tt = a + 0.3
    while tt < b:
        n = int(0.25 * sr); xx = np.arange(n) / sr
        add(fx, sosfilt(butter(2, [400, 3000], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * np.exp(-xx * 14), tt, sr, 0.12)
        tt += 0.31
    brush = ls(7) + M["durs"][7] * 0.55
    n = int(2.0 * sr); xx = np.arange(n) / sr
    add(fx, sosfilt(butter(2, 80, "lowpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * np.sin(np.pi * xx / 2.0) * 6, brush - 0.6, sr, 0.25)
    tilt_t = ls(11) + M["durs"][11] * 0.2
    n = int(2.0 * sr); xx = np.arange(n) / sr
    add(fx, sosfilt(butter(2, [150, 900], "bandpass", fs=sr, output="sos"), np.sin(2 * np.pi * (180 + 40 * np.sin(2 * np.pi * 3 * xx)) * xx)) * np.sin(np.pi * xx / 2.0), tilt_t, sr, 0.06)
    for k in [ls(13) - 0.1 + d for d in (0.0, 0.32, 0.64)]:
        n = int(0.3 * sr); xx = np.arange(n) / sr
        add(fx, (sosfilt(butter(2, [90, 700], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * 3 + np.sin(2 * np.pi * 85 * xx)) * np.exp(-xx * 22), k, sr, 0.45)
    eye_t = ls(17) + M["durs"][17] * 0.55
    L_ = N - int(eye_t * sr); xx = np.arange(L_) / sr
    add(fx, (np.sin(2 * np.pi * 46 * xx) + 0.5 * np.sin(2 * np.pi * 69 * xx)) * np.minimum(1, xx / 1.2), eye_t, sr, 0.12)


def mix():
    sr = M["sr"]; N = int(TOTAL * sr)
    v = np.zeros(N, np.float32)
    for i, t0 in enumerate(starts):
        s, _ = sf.read(f"{OUT}/line{i:02d}.wav"); s = s.astype(np.float32)
        i0 = int(t0 * sr); v[i0:i0 + len(s)] += s[:N - i0]
    v = v / max(np.abs(v).max(), 1e-6) * 0.85
    fx = np.zeros(N, np.float32)
    sfx(fx, sr, np.random.default_rng(1))
    m = v + fx
    m /= max(np.abs(m).max(), 1e-6) / 0.92
    sf.write(f"{OUT}/mix.wav", m, sr)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "info":
        print(round(TOTAL, 2), {k: (round(a, 2), round(b, 2)) for k, (a, b) in SPAN.items()})
    elif len(sys.argv) > 1 and sys.argv[1] == "part":
        import subprocess
        a, b = int(sys.argv[2]), int(sys.argv[3])
        surf = skia.Surface(W, H); c = surf.getCanvas()
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", f"{OUT}/part_{a}.mp4"], stdin=subprocess.PIPE)
        for i in range(a, b):
            c.clear(skia.ColorBLACK); draw(c, i / FPS)
            pr.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        pr.stdin.close(); pr.wait(); print("part done", a, b)
    elif len(sys.argv) > 1 and sys.argv[1] == "frames":
        print(int(round(TOTAL * FPS)))
    elif len(sys.argv) > 1 and sys.argv[1] == "mix":
        mix()
    elif len(sys.argv) > 1:
        render("sw", draw, TOTAL, OUT, None, [float(x) for x in sys.argv[1].split(",")])
    else:
        mix()
        render("sw", draw, TOTAL, OUT, "/home/claude/kz/Still_Water_Part1.mp4")
        print("done", TOTAL)
