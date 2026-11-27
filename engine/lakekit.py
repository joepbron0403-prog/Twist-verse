"""'Lake' split-view house style: above/below the waterline, Kurzgesagt-like flat vector with depth.
Shared by the five voice-variant samples."""
import math, os, json, random
import numpy as np
import soundfile as sf
from kz import *

PALS = {
    "dusk": dict(sky=["#191444", "#5a3a8a", "#e0716a", "#ffad6b"], sun="#ffd789", sun_glow="#ffb46b", land=["#3a2560", "#291a4a"],
                 water=["#2a8a96", "#0e4a5e", "#02111a"], surf="#ffd2a6", ray="#bff6ff", cloud="#f6a1a0", acc="#ffd84d", fog="#0e4a5e", reed="#0b3a44"),
    "night": dict(sky=["#03071a", "#0b1638", "#16305e", "#284a86"], sun="#f2f5ff", sun_glow="#8fb0ff", land=["#0b1631", "#060d22"],
                  water=["#15466a", "#0a2540", "#01060e"], surf="#bcd6ff", ray="#9fc4ff", cloud="#2a3f72", acc="#9fe3ff", fog="#0a2540", reed="#06202f"),
    "dawn": dict(sky=["#33406e", "#8c7aa6", "#e7a5a3", "#ffd9a8"], sun="#fff0c4", sun_glow="#ffc98a", land=["#6c6a8e", "#4e5174"],
                 water=["#4b9c9a", "#1c5d68", "#05191f"], surf="#fff0d8", ray="#e9fff6", cloud="#ffe3d3", acc="#ffcf6b", fog="#1c5d68", reed="#123f44"),
    "winter": dict(sky=["#0c1430", "#26345e", "#53689e", "#8aa0cc"], sun="#eef3ff", sun_glow="#b9cbff", land=["#d9e6f7", "#b5c6e0"],
                   water=["#0f3a4f", "#062232", "#00070c"], surf="#e6f6ff", ray="#a9dcff", cloud="#7d8fbd", acc="#bfe9ff", fog="#062232", reed="#041b26"),
    "day": dict(sky=["#3f8fd8", "#6fb6ec", "#b6dcf7", "#e4f3ff"], sun="#fffbe6", sun_glow="#fff2b0", land=["#4f87b8", "#3a6e9e"],
                water=["#1aa0c6", "#0b5a8c", "#021630"], surf="#ffffff", ray="#e6fdff", cloud="#ffffff", acc="#ffd84d", fog="#0b5a8c", reed="#0a3c58"),
}


# ================================================================ voice variants (all built on af_heart)
VOICES = {
    "V1": dict(label="Heart · warm & slow", mix=[("af_heart", 1.0)], speed=0.95, warm=0.35),
    "V2": dict(label="Heart + Bella · fuller", mix=[("af_heart", 0.7), ("af_bella", 0.3)], speed=1.0, warm=0.15),
    "V3": dict(label="Heart + Nicole · soft & breathy", mix=[("af_heart", 0.6), ("af_nicole", 0.4)], speed=0.95, warm=0.1),
    "V4": dict(label="Heart + Emma · hint of British", mix=[("af_heart", 0.65), ("bf_emma", 0.35)], speed=1.0, warm=0.15),
    "V5": dict(label="Heart + Sky · brighter", mix=[("af_heart", 0.72), ("af_sky", 0.28)], speed=1.03, warm=0.0),
}


def tts_variant(lines, vkey, outdir):
    os.makedirs(outdir, exist_ok=True)
    v = VOICES[vkey]
    mp = f"{outdir}/tts.json"
    key = [vkey, repr(v), lines]
    if os.path.exists(mp) and json.load(open(mp))["key"] == key:
        return json.load(open(mp))
    from kokoro_onnx import Kokoro
    from scipy.signal import butter, sosfilt
    K = Kokoro("/home/claude/tts/kokoro-v1.0.int8.onnx", "/home/claude/tts/voices-v1.0.bin")
    style = sum(K.get_voice_style(n) * w for n, w in v["mix"])
    durs = []
    for i, txt in enumerate(lines):
        s, sr = K.create(txt, voice=style.astype(np.float32), speed=v["speed"], lang="en-us")
        s = np.asarray(s, np.float32)
        if v["warm"]:
            low = sosfilt(butter(2, 300, "lowpass", fs=sr, output="sos"), s)
            s = s + v["warm"] * low
        idx = np.where(np.abs(s) > 0.012 * np.abs(s).max())[0]
        s = s[max(idx[0] - int(0.02 * sr), 0): idx[-1] + int(0.06 * sr)]
        sf.write(f"{outdir}/seg{i}.wav", s, sr)
        durs.append(len(s) / sr)
    m = {"key": key, "durs": durs, "sr": sr}
    json.dump(m, open(mp, "w"))
    return m


# ================================================================ scene pieces
_r = random.Random(3)
STARS = [(_r.uniform(0, W), _r.uniform(0, 800), _r.uniform(1, 3), _r.uniform(0, 6)) for _ in range(90)]
CLOUDS = [(_r.uniform(-200, 1200), _r.uniform(140, 620), _r.uniform(0.6, 1.3), _r.uniform(0.3, 1)) for _ in range(7)]
BIRDS = [(_r.uniform(0, 1), _r.uniform(250, 520), _r.uniform(0.6, 1.1), _r.uniform(0, 6)) for _ in range(5)]
SNOW_P = [(_r.uniform(0, 1), _r.uniform(0, 1), _r.uniform(1.5, 4), _r.uniform(0, 6)) for _ in range(120)]
MOTES = [(_r.uniform(0, W), _r.uniform(0, 1), _r.uniform(1.2, 3.2), _r.uniform(0, 6)) for _ in range(80)]
REEDS = [(_r.uniform(-40, W + 40), _r.uniform(160, 420), _r.uniform(0, 6)) for _ in range(26)]
SPARK = [(_r.uniform(0, W), _r.uniform(0, 6), _r.uniform(0.6, 1.4)) for _ in range(30)]
BUBBLES = [(_r.uniform(0, 1), _r.uniform(0, 1), _r.uniform(3, 9)) for _ in range(30)]


def sky(c, pal, t, WL, sun=(540, None, 95), stars=False, birds=False, snow=False, clouds=True, moon=False):
    s = pal["sky"]
    rect(c, -300, -500, W + 300, WL + 60, P(shader=lin(0, -400, 0, WL, [(0, s[0], 255), (0.5, s[1], 255), (0.85, s[2], 255), (1, s[3], 255)])))
    if stars:
        for x, y, r, ph in STARS:
            circle(c, x, y, r * (0.6 + 0.4 * math.sin(t * 1.8 + ph)), P("#e8eeff", 170 + 80 * math.sin(t * 2 + ph)))
    sx, sy, sr = sun
    sy = WL + 10 if sy is None else sy
    glow(c, sx, sy, sr * 4.5, pal["sun_glow"], 140)
    circle(c, sx, sy, sr, P(pal["sun"]))
    if moon:
        circle(c, sx - sr * 0.3, sy - sr * 0.2, sr * 0.22, P("#000000", 18)); circle(c, sx + sr * 0.35, sy + sr * 0.3, sr * 0.15, P("#000000", 14))
    if clouds:
        for x, y, sc, a in CLOUDS:
            xx = (x + t * 12 * sc) % 1500 - 250
            c.save(); c.translate(xx, y); c.scale(sc, sc)
            col = pal["cloud"]
            for dx, dy, r in ((-90, 10, 55), (-30, -15, 75), (50, -5, 65), (110, 15, 45)):
                circle(c, dx, dy, r, P(col, 150 * a))
            rrect(c, -150, 10, 160, 60, 30, P(col, 150 * a))
            c.restore()
    if birds:
        for x0, y, sc, ph in BIRDS:
            x = (x0 * 1400 + t * 40 * sc) % 1400 - 160
            f = math.sin(t * 8 * sc + ph)
            c.drawPath(poly([(x - 16 * sc, y - 6 * f * sc), (x, y), (x + 16 * sc, y - 6 * f * sc)], close=False), P("#2a1d3d", 220, stroke=3.5 * sc))
    if snow:
        for x0, y0, r, ph in SNOW_P:
            x = (x0 * W + 30 * math.sin(t * 0.8 + ph)) % W
            y = (y0 * (WL + 200) + t * 55 * r / 3) % (WL + 200) - 100
            circle(c, x, y, r, P("#ffffff", 210))


def land(c, pal, WL, t, trees=True, ocean=False, snow=False):
    a, b = pal["land"]
    if ocean:
        rect(c, -300, WL - 3, W + 300, WL + 2, P(a, 160))
        return
    c.drawPath(smooth([(-300, WL), (-100, WL - 120), (220, WL - 70), (420, WL - 160), (760, WL - 60), (1000, WL - 140), (1400, WL - 40), (1400, WL + 20), (-300, WL + 20)], k=0.4), P(a))
    c.drawPath(smooth([(-300, WL), (60, WL - 60), (300, WL - 30), (700, WL - 85), (1100, WL - 30), (1400, WL - 70), (1400, WL + 20), (-300, WL + 20)], k=0.4), P(b))
    if trees:
        r = random.Random(8)
        for i in range(26):
            x = r.uniform(-50, W + 50); h = r.uniform(40, 90)
            base = WL - 25 - 30 * math.sin(x / 170) ** 2
            c.drawPath(poly([(x - h * 0.28, base), (x, base - h), (x + h * 0.28, base)]), P(b if not snow else "#9fb0cc"))


def under(c, pal, t, WL, floor=True, reeds=True):
    w = pal["water"]
    rect(c, -300, WL, W + 300, H + 400, P(shader=lin(0, WL, 0, H + 150, [(0, w[0], 255), (0.38, w[1], 255), (1, w[2], 255)])))
    # caustic shimmer near the surface
    for i in range(7):
        y = WL + 40 + i * 34
        pts = [(x, y + 10 * math.sin(x / 70 + t * 1.4 + i * 1.7) + 6 * math.sin(x / 31 - t * 2 + i)) for x in range(-100, W + 140, 60)]
        c.drawPath(smooth(pts, close=False), P(pal["ray"], 26 - i * 3, stroke=3, blend="plus"))
    if floor:
        c.drawPath(smooth([(-200, H - 120), (200, H - 170), (520, H - 140), (860, H - 190), (1300, H - 130), (1300, H + 100), (-200, H + 100)], k=0.4), P(w[2]))
        for x, y, r in ((120, H - 150, 70), (300, H - 130, 45), (900, H - 170, 80), (1010, H - 140, 50)):
            oval(c, x, y, r, r * 0.6, P(pal["reed"]))
    if reeds:
        for x, h, ph in REEDS:
            if 300 < x < 780:
                continue
            base = H - 140
            sw = 30 * math.sin(t * 0.9 + ph)
            c.drawPath(smooth([(x, base), (x + sw * 0.3, base - h * 0.4), (x + sw * 0.7, base - h * 0.75), (x + sw, base - h)], close=False), P(pal["reed"], stroke=9))


def submerge(c, pal, WL, a=70):
    rect(c, -300, WL + 4, W + 300, H + 400, P(pal["water"][1], a))


def rays_and_motes(c, pal, t, WL, n=7, strength=46):
    for i in range(n):
        x0 = 60 + i * 160 + 40 * math.sin(t * 0.5 + i)
        c.drawPath(poly([(x0, WL), (x0 + 60, WL), (x0 + 280, H), (x0 + 130, H)]),
                   P(shader=lin(0, WL, 0, H, [(0, pal["ray"], strength), (1, pal["ray"], 0)]), blend="plus", blur=12))
    for x, y0, r, ph in MOTES:
        y = WL + 20 + ((y0 * (H - WL)) - t * 18) % (H - WL)
        circle(c, x + 14 * math.sin(t * 0.5 + ph), y, r, P(pal["ray"], 80 + 40 * math.sin(t + ph)))


def bubbles(c, x, y, t, n=8, spread=30, rate=1.0, color="#e6fdff"):
    for i, (bx, ph, r) in enumerate(BUBBLES[:n]):
        u = (t * 0.6 * rate + ph) % 1.0
        circle(c, x + (bx - 0.5) * spread + 10 * math.sin(t * 3 + i), y - u * 380, r * (0.6 + 0.6 * u), P(color, 200 * (1 - u), stroke=2.2))


def surface(c, pal, t, WL, disturb=0.0, cx=540, ice=False):
    # bright refraction band just below the line
    rect(c, -300, WL, W + 300, WL + 70, P(shader=lin(0, WL, 0, WL + 70, [(0, pal["surf"], 70), (1, pal["surf"], 0)]), blend="plus"))
    if ice:
        return
    pts = []
    for x in range(-300, W + 340, 30):
        d = disturb * 18 * math.sin((x - cx) / 55 - t * 6) * math.exp(-abs(x - cx) / 420)
        pts.append((x, WL + 5 * math.sin(x / 90 + t * 1.6) + 3 * math.sin(x / 37 - t * 2.3) + d))
    c.drawPath(smooth(pts, close=False), P(pal["surf"], 220, stroke=5))
    for x, ph, sc in SPARK:
        a = max(0.0, math.sin(t * 2.2 * sc + ph)) ** 6
        if a > 0.02:
            yy = WL + 5 * math.sin(x / 90 + t * 1.6) - 2
            c.drawPath(poly([(x - 14 * sc, yy), (x, yy - 3), (x + 14 * sc, yy), (x, yy + 3)]), P("#ffffff", 255 * a))
            c.drawPath(poly([(x, yy - 10 * sc), (x + 2.5, yy), (x, yy + 10 * sc), (x - 2.5, yy)]), P("#ffffff", 255 * a))


def ripple_rings(c, x, y, t, t0, n=3, col="#ffffff"):
    for i in range(n):
        a = t - t0 - i * 0.35
        if 0 < a < 1.6:
            rx = 40 + 300 * eio(a / 1.6)
            oval(c, x, y, rx, rx * 0.08, P(col, 150 * (1 - a / 1.6), stroke=3))


def depth_fog(c, pal, y0, y1, a=170):
    rect(c, -300, y0, W + 300, y1, P(shader=lin(0, y0, 0, y1, [(0, pal["fog"], 0), (1, pal["fog"], a)])))


def creature(c, x, y, t, L=1500, col_top="#0c2f3d", col_bot="#020c12", spots="#7ffff0", eye=True, fog=None):
    wag = math.sin(t * 2.0)
    pts = [(x + 0.5 * L, y + 10), (x + 0.4 * L, y - 0.1 * L), (x + 0.15 * L, y - 0.125 * L), (x - 0.2 * L, y - 0.085 * L), (x - 0.4 * L, y - 0.025 * L + 0.02 * L * wag),
           (x - 0.52 * L, y - 0.11 * L + 0.04 * L * wag), (x - 0.55 * L, y + 0.01 * L + 0.035 * L * wag), (x - 0.52 * L, y + 0.11 * L + 0.04 * L * wag),
           (x - 0.4 * L, y + 0.03 * L + 0.02 * L * wag), (x - 0.2 * L, y + 0.075 * L), (x + 0.15 * L, y + 0.11 * L), (x + 0.4 * L, y + 0.09 * L)]
    body = smooth(pts, k=0.55)
    c.drawPath(body, P(shader=lin(0, y - 0.13 * L, 0, y + 0.12 * L, [(0, col_top, 255), (1, col_bot, 255)])))
    c.drawPath(smooth([(x + 0.05 * L, y - 0.12 * L), (x - 0.08 * L, y - 0.19 * L + 0.01 * L * wag), (x - 0.17 * L, y - 0.08 * L)], k=0.4), P(col_bot))
    fin = 0.04 * L * math.sin(t * 2.6)
    c.drawPath(smooth([(x + 0.22 * L, y + 0.06 * L), (x + 0.1 * L, y + 0.2 * L + fin), (x + 0.04 * L, y + 0.08 * L)], k=0.4), P(col_bot))
    for i in range(9):
        sx_ = x + 0.32 * L - i * 0.075 * L
        sy_ = y - 0.02 * L + 0.012 * L * math.sin(i)
        a = 0.5 + 0.5 * math.sin(t * 3 + i * 0.8)
        glow(c, sx_, sy_, 22, spots, 120 * a)
        circle(c, sx_, sy_, 4, P(spots, 200 * a))
    if fog:
        c.save(); c.clipPath(body, doAntiAlias=True)
        rect(c, x - L, y - L, x + L, y + L, P(fog[0], fog[1]))
        c.restore()
    if eye:
        ex, ey = x + 0.37 * L, y - 0.03 * L
        glow(c, ex, ey, 120, "#c8fff2", 170)
        circle(c, ex, ey, 22, P("#eafffa"))
        oval(c, ex + 4, ey, 5, 15, P("#02110f"))


def boat(c, x, y, rock, t, row=1.0, person_kw=None, look_down=0.0):
    c.save(); c.translate(x, y); c.rotate(rock)
    ph = t * 2.6
    kw = dict(light=1, rim="#ffb46b", rim2="#7fe3ff", body="#c84a5a", body_d="#9a3242", hair="#3a2420", legs=False)
    if person_kw:
        kw.update(person_kw)
    person(c, 0, -230 + 18 * look_down, 52, hL=(-1.9 + 0.6 * math.sin(ph) * row, 2.6 + 0.4 * math.cos(ph) * row),
           hR=(1.9 - 0.6 * math.sin(ph) * row, 2.6 + 0.4 * math.cos(ph) * row), tilt=10 * look_down, **kw)
    for side in (-1, 1):
        a = math.radians(25 + 18 * math.sin(ph) * row) * side
        x0, y0 = side * 95, -95
        c.drawLine(x0, y0, x0 + side * 290 * math.cos(abs(a)), y0 + 290 * math.sin(abs(a)), P("#7a4a2c", stroke=10))
        ex_, ey_ = x0 + side * 290 * math.cos(abs(a)), y0 + 290 * math.sin(abs(a))
        oval(c, ex_, ey_, 26, 10, P("#7a4a2c"))
    hull = smooth([(-235, -72), (235, -72), (178, 42), (-178, 42)], k=0.2)
    c.drawPath(hull, P(shader=lin(0, -72, 0, 42, [(0, "#b06d40", 255), (1, "#6e3c22", 255)])))
    for yy in (-40, -8, 22):
        c.drawLine(-210 + abs(yy) * 0.3, yy, 210 - abs(yy) * 0.3, yy, P("#7d4527", 160, stroke=3))
    rect(c, -238, -80, 238, -64, P("#d08b57"))
    c.restore()


def mixdown2(outdir, starts, total, m, sfx_fn=None):
    mixdown(outdir, starts, total, m, sfx_fn)


def voice_label(c, vkey, t):
    a = 1.0 - eio((t - 2.2) / 0.6)
    if a <= 0:
        return
    f = font(30)
    txt = f"VOICE {vkey[1]} · {VOICES[vkey]['label'].upper()}"
    w = f.measureText(txt)
    rrect(c, 40, 60, 40 + w + 40, 112, 26, P("#000000", 110 * a))
    c.drawString(txt, 60, 97, f, P("#ffffff", 230 * a))
