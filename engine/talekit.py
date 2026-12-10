"""Tale engine: standalone lake-style horror shorts. A tale module defines SLUG, TITLE, PAL, LINES, SCENES, QUESTION, SFX;
this file provides props, threats, voice, timeline, captions, end card, sound and rendering."""
import sys, os, math, random, json, subprocess
import numpy as np
import soundfile as sf
from kz import *
from lakekit import *
from scipy.signal import butter, sosfilt

TALES = "/home/claude/tales"
SPEED = 1.06

# ================================================================ props
SKIN_PALE = "#c9dad6"


def ice_slab(c, WL, clear=False):
    if clear:
        rect(c, -300, WL - 30, W + 300, WL + 45, P(shader=lin(0, WL - 30, 0, WL + 45, [(0, "#e6f6ff", 150), (1, "#9cc6e4", 120)])))
    else:
        rect(c, -300, WL - 30, W + 300, WL + 45, P(shader=lin(0, WL - 30, 0, WL + 45, [(0, "#f2fbff", 255), (0.3, "#cfe7f6", 255), (1, "#8fb7d4", 255)])))
    rect(c, -300, WL - 34, W + 300, WL - 24, P("#ffffff", 230))
    r = random.Random(3)
    for i in range(14):
        x = r.uniform(-100, W + 100)
        c.drawLine(x, WL - 20, x + r.uniform(-60, 60), WL + 40, P("#b9d6ea", 140, stroke=2))


def snowfall(c, t, top=-100, bottom=2000, k=1.0):
    for x0, y0, r, ph in SNOW_P:
        x = (x0 * W + 30 * math.sin(t * 0.8 + ph)) % W
        y = top + (y0 * (bottom - top) + t * 55 * r / 3) % (bottom - top)
        circle(c, x, y, r * k, P("#ffffff", 200))


def deep_eyes(c, cx, hy, op, w=320, size=1.0, body=True):
    if body:
        oval(c, cx, hy + 60 * size, 560 * size, 260 * size, P("#010509"))
    if op <= 0.01:
        return
    for ex in (cx - w / 2, cx + w / 2):
        glow(c, ex, hy, 170 * size * op, "#d8fff1", 160 * op)
        oval(c, ex, hy, 62 * size, 40 * size * op + 0.5, P("#e8fff6"))
        oval(c, ex + 6, hy, 9 * size, 34 * size * op + 0.5, P("#03100c"))


def pale_hand(c, x, y, ang, sc=1.0, a=255, arm=220):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.drawLine(0, 0, 0, arm, P("#c9dad6", a, stroke=34))
    rrect(c, -30, -50, 30, 10, 22, P("#d7e6e2", a))
    for i in range(4):
        rrect(c, -28 + i * 15, -96, -16 + i * 15, -40, 7, P("#d7e6e2", a))
    rrect(c, 26, -46, 52, -30, 8, P("#d7e6e2", a))
    c.restore()


def pale_face(c, x, y, r=78, smile=True, a=255, hair=None):
    if hair:
        c.drawPath(smooth([(x - r * 1.1, y - r * 0.2), (x - r * 1.3, y + r * 2.2), (x + r * 1.3, y + r * 2.2), (x + r * 1.1, y - r * 0.2), (x, y - r * 1.15)]), P(hair, a))
    circle(c, x, y, r, P(SKIN_PALE, a))
    for ex in (-0.36, 0.36):
        oval(c, x + ex * r, y - 0.08 * r, 0.14 * r, 0.19 * r, P("#020608", a))
    if smile:
        c.drawPath(smooth([(x - 0.4 * r, y + 0.42 * r), (x, y + 0.58 * r), (x + 0.4 * r, y + 0.42 * r)], close=False), P("#020608", a, stroke=r * 0.07))


def you_kw(**kw):
    d = dict(light=1, rim="#bcd6ff", rim2="#7fe3ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", shoe="#f0c8a8", long_hair=True, hair="#1c1426")
    d.update(kw)
    return d


def raft(c, x, y, sc=1.0, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(sc, sc)
    for bx in (-120, 120):
        oval(c, bx, 40, 70, 46, P("#2b3540")); oval(c, bx - 10, 30, 50, 22, P("#3d4b58"))
    rrect(c, -230, -36, 230, 4, 6, P("#8a6040"))
    for xx in range(-230, 231, 46):
        c.drawLine(xx, -36, xx, 4, P("#6a4630", stroke=3))
    rect(c, -232, -40, 232, -32, P("#a9784f"))
    c.restore()


def dock(c, WL, x1=590, piles=(60, 300, 540)):
    for px in piles:
        rect(c, px - 18, WL - 70, px + 18, H, P("#5a3b2a")); rect(c, px - 18, WL - 70, px - 6, H, P("#7a5238"))


def dock_top(c, WL, x1=590):
    rrect(c, -60, WL - 70, x1, WL - 40, 6, P("#9a6a45"))
    for x in range(-60, x1, 70):
        c.drawLine(x, WL - 70, x, WL - 40, P("#7a5238", stroke=3))
    rect(c, -60, WL - 44, x1, WL - 36, P("#6a4430"))


def buoy(c, x, y, t, col="#e0453a"):
    bob = 6 * math.sin(t * 1.6 + x)
    c.save(); c.translate(x, y + bob); c.rotate(4 * math.sin(t * 1.2 + x))
    c.drawPath(smooth([(-34, 0), (-24, -70), (0, -86), (24, -70), (34, 0)], k=0.3), P(col))
    rect(c, -36, -14, 36, 0, P("#ffffff"))
    rect(c, -4, -110, 4, -84, P("#333333"))
    c.restore()


def church(c, x, base, sc=1.0, candles=0.0, t=0.0):
    c.save(); c.translate(x, base); c.scale(sc, sc)
    col = "#0b2a3c"
    rect(c, -200, -260, 140, 0, P(col))
    c.drawPath(poly([(-220, -260), (-30, -400), (160, -260)]), P(col))
    rect(c, 140, -520, 240, 0, P(col))
    c.drawPath(poly([(130, -520), (190, -720), (250, -520)]), P(col))
    c.drawLine(190, -720, 190, -780, P(col, stroke=10)); c.drawLine(165, -755, 215, -755, P(col, stroke=10))
    for wx in (-150, -70, 10, 90):
        rrect(c, wx - 18, -200, wx + 18, -110, 18, P("#06192a"))
        if candles > 0:
            fl = 0.8 + 0.2 * math.sin(t * 11 + wx)
            rrect(c, wx - 18, -200, wx + 18, -110, 18, P("#ffc46b", 230 * candles * fl))
            glow(c, wx, -155, 90, "#ffb35a", 120 * candles * fl)
    circle(c, 190, -440, 34, P("#06192a"))
    c.restore()


def heads(c, WL, t, xs, cols, pale=None):
    for i, (x, col) in enumerate(zip(xs, cols)):
        bob = 6 * math.sin(t * 1.5 + i * 1.3)
        y = WL - 14 + bob
        if pale is not None and i == pale:
            circle(c, x, y, 26, P(SKIN_PALE))
            for ex in (-9, 9):
                oval(c, x + ex, y - 2, 4, 6, P("#020608"))
            c.drawPath(smooth([(x - 26, y - 4), (x - 30, y + 30), (x - 20, y + 40)], close=False), P("#101418", stroke=8))
            continue
        circle(c, x, y, 24, P("#f3c6a5"))
        c.drawPath(smooth([(x - 26, y - 2), (x - 18, y - 24), (x + 18, y - 24), (x + 26, y - 2), (x, y - 12)], k=0.4), P(col))
        for ex in (-8, 8):
            circle(c, x + ex, y + 2, 3, P("#1c1220"))


def legs_under(c, WL, t, xs, depth=150):
    for i, x in enumerate(xs):
        k = math.sin(t * 3 + i)
        c.drawLine(x - 8, WL + 40, x - 14 + 10 * k, WL + depth, P("#e0a888", 200, stroke=12))
        c.drawLine(x + 8, WL + 40, x + 14 - 10 * k, WL + depth, P("#e0a888", 200, stroke=12))
        rect(c, x - 22, WL + 10, x + 22, WL + 60, P("#3a6ea8", 200))


def walker(c, x, y, s, t, ph=0.0, pale=False):
    c.save(); c.translate(x, y); c.rotate(180); c.scale(-1, 1)
    a = math.sin(t * 3 + ph)
    sk = SKIN_PALE if pale else "#0b1a24"
    person(c, 0, -5.9 * s, s, light=1, rim="#5a7a96", body="#06131c", body_d="#030a10", pants="#06131c", shoe="#06131c", skin=sk, skin_d=sk,
           hair="#03080c", hL=(-1.2, 3.2 - 0.3 * a), hR=(1.2, 3.2 + 0.3 * a), fL=(-0.4 + 0.5 * a, 5.75), fR=(0.4 - 0.5 * a, 5.75), legs=True,
           eyes="wide", pupil=0.4, mouth="smile" if pale else "none")
    c.restore()


def mirror_person(c, x, WL, y_head, s, **kw):
    """Draw a person reflected in the water (flip around the waterline)."""
    c.save(); c.translate(0, 2 * WL); c.scale(1, -1)
    person(c, x, y_head, s, **kw)
    c.restore()


def diver(c, x, y, s, t, look=0.0, eyes="open", tilt=-8, hands=None):
    fl = math.sin(t * 1.1)
    c.save(); c.translate(x, y); c.rotate(tilt + 3 * fl)
    rrect(c, 58, 88, 108, 248, 22, P("#f2c12e"))
    hL, hR = hands or ((-2.0, 2.6 + 0.2 * fl), (1.8, 2.9 - 0.2 * fl))
    person(c, 0, 0, s, light=1, rim="#e6fdff", rim2="#7fe3ff", body="#1f2a3a", body_d="#121a26", pants="#1f2a3a", shoe="#f2c12e",
           hL=hL, hR=hR, fL=(-0.6 + 0.3 * math.sin(t * 2), 5.7), fR=(0.6 - 0.3 * math.sin(t * 2), 5.6), legs=True, hair="#1f2a3a", eyes=eyes, mouth="none", look=look)
    rrect(c, -50, -28, 50, 32, 16, P("#1b2330")); rrect(c, -42, -20, 42, 24, 12, P("#8fe7ff", 120)); rrect(c, -36, -16, -6, -6, 5, P("#ffffff", 90))
    c.restore()


def cabin_shore(c, WL, t, x0=0, sc=1.0, fire=1.0, window=1.0):
    c.save(); c.translate(x0, WL); c.scale(sc, sc)
    c.drawPath(poly([(-400, 8), (-400, -60), (-300, -80), (-40, -110), (300, -70), (560, -20), (640, 8)]), P("#0a1428"))
    r = random.Random(4)
    for i in range(14):
        x = r.uniform(-380, 520); h = r.uniform(120, 220); base = -70 - 30 * math.sin((x + 300) / 300)
        c.drawPath(poly([(x - h * 0.27, base + 10), (x, base - h), (x + h * 0.27, base + 10)]), P("#060d1e"))
    c.drawPath(poly([(60, -95), (60, -200), (130, -260), (200, -200), (200, -95)]), P("#12203a"))
    rect(c, 110, -170, 150, -135, P("#ffcf7a", 255 * window))
    if window > 0:
        glow(c, 130, -152, 90, "#ffb35a", 90 * window)
    if fire > 0:
        fl = 0.8 + 0.2 * math.sin(t * 17) * math.sin(t * 6.3)
        glow(c, 330, -80, 220 * fl, "#ff9a3c", 160 * fire)
        c.drawPath(smooth([(304, -62), (322, -120 - 20 * fl), (334, -96), (346, -135 - 15 * fl), (358, -62)], k=0.4), P("#ffb347", 255 * fire))
    c.restore()


def flashlight_beam(c, x, y, ang, length=900, spread=0.16, a=150):
    p1 = (x + length * math.cos(ang - spread), y + length * math.sin(ang - spread))
    p2 = (x + length * math.cos(ang + spread), y + length * math.sin(ang + spread))
    c.drawPath(poly([(x, y), p1, p2]), P(shader=rad(x, y, length, [(0, "#fff3c9", a), (1, "#fff3c9", 0)]), blend="plus"))


# ================================================================ standard scene backdrops
def backdrop(c, cam, pal, t, WL, ice=False, stars=None, moon=None, sun=None, snow=False, birds=False, ocean=False, floor=True, reeds=True, trees=True):
    night = pal in (PALS["night"], PALS["winter"])
    stars = night if stars is None else stars
    moon = night if moon is None else moon
    sun = sun or ((820, 300, 64) if night else (540, WL + 12, 95))
    cam.push(0.35)
    sky(c, pal, t, WL - (30 if ice else 0), sun=sun, stars=stars, moon=moon, birds=birds)
    land(c, pal, WL - (30 if ice else 0), t, trees=trees, ocean=ocean, snow=ice)
    cam.pop()
    cam.push(0.85)
    under(c, pal, t, WL + (45 if ice else 0), floor=floor, reeds=reeds)
    cam.pop()


def water_front(c, cam, pal, t, WL, ice=False, disturb=0.3, cx=540, rays=5, strength=26, tint=75):
    cam.push(0.85)
    w0 = WL + (45 if ice else 0)
    submerge(c, pal, w0 + 3, tint)
    rays_and_motes(c, pal, t, w0, n=rays, strength=strength)
    surface(c, pal, t, w0, disturb=disturb, cx=cx, ice=ice)
    cam.pop()


# ================================================================ runner
VOICE_OPTS = {
    "friend": dict(voice="am_liam", speed=1.1, kind="distant"),
    "kid": dict(voice="af_sky", speed=1.05, kind="near"),
    "girl": dict(voice="af_bella", speed=1.05, kind="near"),
    "below": dict(voice="af_nicole", speed=0.85, kind="below"),
    "you": dict(voice="am_liam", speed=1.05, kind="near"),
}


class Tale:
    def __init__(self, mod):
        self.m = mod
        self.slug = mod.SLUG
        self.out = f"{TALES}/{self.slug}"
        os.makedirs(self.out, exist_ok=True)
        self.pal = PALS[mod.PAL]
        self.acc = self.pal["acc"]
        self.build_voice()
        self.timeline()

    def build_voice(self):
        mp = f"{self.out}/tts.json"
        from hooks import HOOKS
        self.HOOK = getattr(self.m, "HOOK", HOOKS.get(self.slug))
        lines = list(self.m.LINES) + ([("hook", self.HOOK[0], self.HOOK[1])] if self.HOOK else [])
        self.ALL = lines
        key = ["v2", SPEED, repr(VOICES["V3"]), [list(l[1:]) if len(l) > 3 else [l[1]] for l in lines]]
        if os.path.exists(mp) and json.load(open(mp))["key"] == key:
            self.M = json.load(open(mp)); return
        from kokoro_onnx import Kokoro
        K = Kokoro("/home/claude/tts/kokoro-v1.0.int8.onnx", "/home/claude/tts/voices-v1.0.bin")
        v = VOICES["V3"]
        narr = sum(K.get_voice_style(n) * w for n, w in v["mix"]).astype(np.float32)
        durs = []
        for i, L_ in enumerate(lines):
            opt = VOICE_OPTS.get(L_[3]) if len(L_) > 3 else None
            if opt:
                s, sr = K.create(L_[1], voice=opt["voice"], speed=opt["speed"], lang="en-us")
            else:
                s, sr = K.create(L_[1], voice=narr, speed=SPEED, lang="en-us")
            s = np.asarray(s, np.float32)
            if opt and opt["kind"] == "distant":
                s = sosfilt(butter(2, [350, 3400], "bandpass", fs=sr, output="sos"), s) * 1.6
                o = np.zeros(len(s) + int(0.9 * sr), np.float32); o[:len(s)] += s
                for d, g in ((0.21, 0.35), (0.43, 0.18), (0.68, 0.08)):
                    o[int(d * sr):int(d * sr) + len(s)] += s * g
                s = o * 0.75
            elif opt and opt["kind"] == "below":
                s = sosfilt(butter(2, 1800, "lowpass", fs=sr, output="sos"), s) * 1.4
                o = np.zeros(len(s) + int(1.2 * sr), np.float32); o[:len(s)] += s
                for d, g in ((0.13, 0.5), (0.31, 0.3), (0.55, 0.15)):
                    o[int(d * sr):int(d * sr) + len(s)] += s * g
                s = o * 0.7
            elif not opt:
                s = s + v["warm"] * sosfilt(butter(2, 300, "lowpass", fs=sr, output="sos"), s)
            idx = np.where(np.abs(s) > 0.012 * np.abs(s).max())[0]
            s = s[max(idx[0] - int(0.02 * sr), 0): idx[-1] + int(0.06 * sr)]
            sf.write(f"{self.out}/line{i:02d}.wav", s, sr)
            durs.append(len(s) / sr)
        self.M = {"key": key, "durs": durs, "sr": sr}
        json.dump(self.M, open(mp, "w"))

    def timeline(self):
        D = self.M["durs"]; nb = len(self.m.LINES)
        self.HD = (D[nb] + 0.45) if self.HOOK else 0.0
        t, prev, starts = self.HD + (0.12 if self.HOOK else 0.1), None, []
        for (sc, *_), d in zip(self.m.LINES, D):
            if prev is not None:
                t += 0.32 if sc != prev else 0.16
            starts.append(t); t += d; prev = sc
        self.starts = starts
        self.CARD_T = t + 0.25
        self.TOTAL = self.CARD_T + 2.4
        scn = {}
        for i, L_ in enumerate(self.m.LINES):
            scn.setdefault(L_[0], starts[i] - 0.25)
        scn[min(scn)] = self.HD
        self.order = sorted(scn)
        self.span = {k: (scn[k], scn[self.order[j + 1]] if j + 1 < len(self.order) else self.TOTAL) for j, k in enumerate(self.order)}
        def wl(txt, t0, d):
            ws = txt.split(); wt = [len(w) + 1.5 for w in ws]; acc = t0; out = []
            for w, x in zip(ws, wt):
                dd = d * x / sum(wt); out.append((w, acc, acc + dd)); acc += dd
            return out
        self.words = []
        for i, L_ in enumerate(self.m.LINES):
            self.words += wl(L_[2], starts[i], D[i])
        self.hwords = wl(self.HOOK[1], 0.05, D[nb]) if self.HOOK else []

    def ls(self, i):
        return self.starts[i]

    def ev(self, i, frac=0.0):
        return self.starts[i] + self.M["durs"][i] * frac

    # ------------------------------------------------------------ overlays
    def tag(self, c, t):
        return
        a = 1.0 - eio((t - 4.0) / 0.8)
        if a <= 0:
            return
        f = font(34); f2 = font(22)
        title = self.m.TITLE.upper()
        w_ = max(f.measureText(title), f2.measureText("A LAKE STORY")) + 44
        rrect(c, 40, 70, 40 + w_, 160, 22, P("#030712", 150 * a))
        c.drawString("A LAKE STORY", 62, 104, f2, P(self.acc, 230 * a))
        c.drawString(title, 62, 142, f, P("#ffffff", 255 * a))

    def card(self, c, t):
        u = t - self.CARD_T
        if u < 0:
            return
        a = eio(u / 0.25)
        rect(c, 0, 0, W, H, P("#010409", 120 * a))
        q = self.m.QUESTION
        f2 = font(92)
        lines, cur = [], ""
        for w in q.split():
            test = (cur + " " + w).strip()
            if f2.measureText(test) > W - 140 and cur:
                lines.append(cur); cur = w
            else:
                cur = test
        lines.append(cur)
        y0 = 760
        for i, ln in enumerate(lines):
            b = eio((u - i * 0.08) / 0.25)
            c.drawString(ln, W / 2 - f2.measureText(ln) / 2 + 4, y0 + i * 108 + 6, f2, P("#000000", 160 * b, blur=8))
            c.drawString(ln, W / 2 - f2.measureText(ln) / 2, y0 + i * 108 - 16 * (1 - b), f2, P("#ffffff", 255 * b))
        b = eio((u - 0.35) / 0.3)
        f3 = font(50); s1 = "COMMENT YOUR ANSWER"
        y3 = y0 + len(lines) * 108 + 40
        rrect(c, W / 2 - f3.measureText(s1) / 2 - 40, y3 - 62, W / 2 + f3.measureText(s1) / 2 + 40, y3 + 28, 45, P(self.acc, 235 * b))
        c.drawString(s1, W / 2 - f3.measureText(s1) / 2, y3, f3, P("#06101f", 255 * b))

    def hook(self, c, t):
        """cold open: the scariest moment first, punched in, with the hook line."""
        k, lt = self.HOOK[2], self.HOOK[3]
        c.save()
        zb, cx, cy = (self.HOOK[4:7] if len(self.HOOK) > 4 else (1.0, W / 2, H / 2))
        z = zb * (1.16 - 0.06 * eio(t / self.HD))
        c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
        self.m.SCENES[k](c, lt + 0.5 * t, self.span[k][0] + lt + 0.5 * t, self)
        c.restore()
        vignette(c, 0.7)
        captions(c, self.hwords, t, self.acc, y=getattr(self.m, "HOOK_Y", 430), size=84)

    def draw(self, c, t):
        XF = 0.5
        if self.HOOK and t < self.HD:
            self.hook(c, t)
            u = (self.HD - t) / 0.12
            if u < 1:
                rect(c, 0, 0, W, H, P("#ffffff", 200 * (1 - u)))
            return
        cur = max(k for k in self.order if self.span[k][0] <= t)
        self.m.SCENES[cur](c, t - self.span[cur][0], t, self)
        j = self.order.index(cur)
        if j > 0:
            prv = self.order[j - 1]; u = (t - self.span[cur][0]) / XF
            if u < 1:
                c.saveLayerAlpha(None, int(255 * (1 - eio(u))))
                self.m.SCENES[prv](c, t - self.span[prv][0], t, self)
                c.restore()
        vignette(c, 0.5)
        if self.HOOK and t - self.HD < 0.2:
            rect(c, 0, 0, W, H, P("#ffffff", 200 * (1 - (t - self.HD) / 0.2)))
        if t < self.CARD_T:
            y = getattr(self.m, "CAP_Y", {}).get(cur, 470)
            captions(c, self.words, t, self.acc, y=y)
        self.tag(c, t)
        self.card(c, t)

    # ------------------------------------------------------------ sound
    def mix(self):
        sr = self.M["sr"]; N = int(self.TOTAL * sr)
        v = np.zeros(N, np.float32)
        st = list(self.starts) + ([0.05] if self.HOOK else [])
        for i, t0 in enumerate(st):
            s, _ = sf.read(f"{self.out}/line{i:02d}.wav"); s = s.astype(np.float32)
            i0 = int(t0 * sr); v[i0:i0 + len(s)] += s[:N - i0]
        v = v / max(np.abs(v).max(), 1e-6) * 0.85
        fx = np.zeros(N, np.float32)
        rng = np.random.default_rng(1)
        x = np.arange(N) / sr
        amb = getattr(self.m, "AMBIENCE", "water")
        if amb == "water":
            fx += sosfilt(butter(2, [200, 900], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * x)) ** 2 * 0.05
        elif amb == "wind":
            fx += sosfilt(butter(2, [300, 1400], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * 0.018 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.1 * x))
        elif amb == "under":
            fx += sosfilt(butter(2, 200, "lowpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * 0.08
        for kind, tt in self.m.SFX(self):
            if tt >= self.HD:
                sfx_event(fx, sr, rng, kind, tt, N)
        if self.HOOK:
            sfx_event(fx, sr, rng, "swell", 0.0, N)
            sfx_event(fx, sr, rng, "rewind", self.HD - 0.35, N)
        m = v + fx
        m /= max(np.abs(m).max(), 1e-6) / 0.92
        sf.write(f"{self.out}/mix.wav", m, sr)

    def render_part(self, a, b):
        surf = skia.Surface(W, H); c = surf.getCanvas()
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", f"{self.out}/part_{a}.mp4"], stdin=subprocess.PIPE)
        for i in range(a, b):
            c.clear(skia.ColorBLACK); self.draw(c, i / FPS)
            pr.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        pr.stdin.close(); pr.wait()

    def stills(self, ts):
        surf = skia.Surface(W, H); c = surf.getCanvas()
        for t in ts:
            c.clear(skia.ColorBLACK); self.draw(c, t)
            surf.makeImageSnapshot().save(f"{self.out}/still_{t:05.2f}.png", skia.kPNG)


def sfx_event(fx, sr, rng, kind, t, N):
    def burst(n, lo, hi):
        return sosfilt(butter(2, [lo, hi], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, n))
    if kind == "knock":
        n = int(0.3 * sr); xx = np.arange(n) / sr
        add(fx, (burst(n, 90, 700) * 3 + np.sin(2 * np.pi * 85 * xx)) * np.exp(-xx * 22), t, sr, 0.45)
    elif kind == "hum":
        L_ = N - int(t * sr)
        if L_ > 0:
            xx = np.arange(L_) / sr
            add(fx, (np.sin(2 * np.pi * 46 * xx) + 0.5 * np.sin(2 * np.pi * 69 * xx)) * np.minimum(1, xx / 1.2), t, sr, 0.11)
    elif kind == "swell":
        n = int(2.5 * sr); xx = np.arange(n) / sr
        add(fx, sosfilt(butter(2, 70, "lowpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * np.sin(np.pi * xx / 2.5) * 6, t, sr, 0.3)
    elif kind == "splash":
        n = int(0.5 * sr); xx = np.arange(n) / sr
        add(fx, burst(n, 400, 4000) * np.exp(-xx * 8), t, sr, 0.15)
    elif kind == "bell":
        n = int(3.5 * sr); xx = np.arange(n) / sr
        b = sum(np.sin(2 * np.pi * f * xx) * g for f, g in ((220, 1), (440, 0.5), (563, 0.4), (880, 0.2))) * np.exp(-xx * 1.1)
        add(fx, sosfilt(butter(2, 1500, "lowpass", fs=sr, output="sos"), b), t, sr, 0.18)
    elif kind == "tug":
        n = int(0.4 * sr); xx = np.arange(n) / sr
        add(fx, np.sin(2 * np.pi * (300 + 900 * xx) * xx) * np.exp(-xx * 10), t, sr, 0.05)
    elif kind == "crack":
        n = int(1.8 * sr); xx = np.arange(n) / sr
        add(fx, burst(n, 800, 5000) * (rng.random(n) > 0.85) * np.exp(-xx * 1.6), t, sr, 0.2)
        add(fx, np.sin(2 * np.pi * 50 * xx) * np.exp(-xx * 2.5), t, sr, 0.22)
    elif kind == "bubbles":
        for i in range(20):
            n = int(0.06 * sr); xx = np.arange(n) / sr
            add(fx, np.sin(2 * np.pi * (300 + 6000 * xx) * xx) * np.exp(-xx * 40), t + i * 0.1 + rng.uniform(0, 0.06), sr, 0.06)
    elif kind == "skate":
        n = int(0.8 * sr); xx = np.arange(n) / sr
        add(fx, burst(n, 2000, 7000) * np.sin(np.pi * xx / 0.8), t, sr, 0.04)
    elif kind == "oars":
        n = int(0.35 * sr); xx = np.arange(n) / sr
        add(fx, burst(n, 300, 2000) * np.exp(-xx * 10), t, sr, 0.09)
    elif kind == "rewind":
        n = int(0.45 * sr); xx = np.arange(n) / sr
        add(fx, burst(n, 600, 6000) * (xx / 0.45) ** 2 * 3, t, sr, 0.12)
    elif kind == "click":
        n = int(0.03 * sr); add(fx, rng.normal(0, 1, n) * np.exp(-np.arange(n) / sr * 200), t, sr, 0.25)
    elif kind == "whistle":
        n = int(0.6 * sr); xx = np.arange(n) / sr
        add(fx, np.sin(2 * np.pi * 2900 * xx + 30 * np.sin(2 * np.pi * 30 * xx)) * np.minimum(1, xx * 20) * np.exp(-xx * 3), t, sr, 0.05)


def main(mod):
    T = Tale(mod)
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "info":
        print(T.slug, round(T.TOTAL, 2), {k: (round(a, 1), round(b, 1)) for k, (a, b) in T.span.items()})
    elif cmd == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [0.8, T.HD - 0.3] + [T.span[k][0] + (T.span[k][1] - T.span[k][0]) * 0.6 for k in T.order] + [T.CARD_T + 1.5]
        T.stills(ts)
    elif cmd == "part":
        T.render_part(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "build":
        n = int(round(T.TOTAL * FPS)); h = n // 2
        T.mix()
        pa = subprocess.Popen([sys.executable, sys.argv[0], "part", "0", str(h)])
        pb = subprocess.Popen([sys.executable, sys.argv[0], "part", str(h), str(n)])
        pa.wait(); pb.wait()
        open(f"{T.out}/list.txt", "w").write(f"file 'part_0.mp4'\nfile 'part_{h}.mp4'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T.out}/list.txt", "-c", "copy", f"{T.out}/video.mp4"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{T.out}/video.mp4", "-i", f"{T.out}/mix.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{TALES}/{T.slug}.mp4"], check=True)
        print("built", T.slug, round(T.TOTAL, 2))


# ================================================================ extra props
def boat_custom(c, x, y, rock, t, s=52, hL=None, hR=None, row=0.0, oars=True, look_down=0.0, **kw):
    c.save(); c.translate(x, y); c.rotate(rock)
    ph = t * 2.6
    hL = hL or (-1.9 + 0.6 * math.sin(ph) * row, 2.6 + 0.4 * math.cos(ph) * row)
    hR = hR or (1.9 - 0.6 * math.sin(ph) * row, 2.6 + 0.4 * math.cos(ph) * row)
    d = dict(light=1, rim="#ffb46b", rim2="#7fe3ff", body="#c84a5a", body_d="#9a3242", hair="#3a2420", legs=False)
    d.update(kw)
    person(c, 0, -230 * s / 52 + 18 * look_down, s, hL=hL, hR=hR, tilt=d.pop("tilt", 10 * look_down), **d)
    if oars:
        for side in (-1, 1):
            a = math.radians(25 + 18 * math.sin(ph) * row) * side
            x0, y0 = side * 95, -95
            ex_, ey_ = x0 + side * 290 * math.cos(abs(a)), y0 + 290 * math.sin(abs(a))
            c.drawLine(x0, y0, ex_, ey_, P("#7a4a2c", stroke=10)); oval(c, ex_, ey_, 26, 10, P("#7a4a2c"))
    hull = smooth([(-235, -72), (235, -72), (178, 42), (-178, 42)], k=0.2)
    c.drawPath(hull, P(shader=lin(0, -72, 0, 42, [(0, "#b06d40", 255), (1, "#6e3c22", 255)])))
    for yy in (-40, -8, 22):
        c.drawLine(-210 + abs(yy) * 0.3, yy, 210 - abs(yy) * 0.3, yy, P("#7d4527", 160, stroke=3))
    rect(c, -238, -80, 238, -64, P("#d08b57"))
    c.restore()


def fisher(c, x, WL, t, s=52, eyes="open", mouth="none", look=0.5, lean=0.0, hy=0.0, rod=True, bend=0.0, line_to=None, beanie="#e04a5a", body="#2f7d6d", body_d="#205a4f"):
    rrect(c, x - 50, WL - 130, x + 50, WL - 30, 10, P("#d65a4a")); rect(c, x - 54, WL - 136, x + 54, WL - 124, P("#b8483a"))
    hy_ = WL - 130 - 3.25 * s
    person(c, x, hy_, s, light=-1, rim="#dfe8ff", rim2="#ffb46b", body=body, body_d=body_d, pants="#3a3550", shoe="#2a2630",
           hL=(-0.5, 2.8), hR=(1.4, 2.4), fL=(-0.9, 5.7), fR=(0.6, 5.7), legs=True, hair="#3a2420",
           eyes=eyes, mouth=mouth, look=look, lean=lean, hy=hy, blink=(eyes == "open" and (t % 2.4) < 0.12))
    if beanie:
        c.drawPath(smooth([(x - 58, hy_ - 10), (x, hy_ - 82), (x + 58, hy_ - 10)], k=0.35), P(beanie)); circle(c, x, hy_ - 80, 14, P("#ffffff"))
    if rod:
        hx, hyy = x + 1.4 * s, hy_ + 2.4 * s
        tip = (x + 290, WL - 330 + 120 * bend)
        c.drawPath(smooth([(hx, hyy), (x + 190, WL - 330 + 40 * bend), tip], close=False), P("#3a2a20", stroke=6))
        if line_to:
            c.drawLine(*tip, *line_to, P("#dfefff", 220, stroke=2.5))


def skater(c, x, ice_top, s, t, speed=1.0, look=0.3, eyes="open", mouth="none", glide=True, **kw):
    ph = t * 2.2 * speed
    k = math.sin(ph) if glide else 0.0
    d = you_kw(rim="#dfe8ff", body="#3a6ea8", body_d="#2a5288", pants="#2b2f4a", shoe="#e9eef5")
    d.update(kw)
    person(c, x, ice_top - 5.75 * s, s, hL=(-1.6 - 0.4 * k, 2.6), hR=(1.6 - 0.4 * k, 2.4), fL=(-0.6 + 0.9 * max(k, 0), 5.75), fR=(0.6 - 0.9 * max(-k, 0), 5.75),
           legs=True, lean=8 * speed if glide else 0, look=look, eyes=eyes, mouth=mouth, **d)
    for fx_ in (-0.6 + 0.9 * max(k, 0), 0.6 - 0.9 * max(-k, 0)):
        c.drawLine(x + fx_ * s - 0.35 * s, ice_top + 4, x + fx_ * s + 0.45 * s, ice_top + 4, P("#c9d3df", stroke=4))


def guard_chair(c, x, base, h=300):
    for dx in (-60, 60):
        c.drawLine(x + dx, base, x + dx * 0.6, base - h, P("#f2f2f2", stroke=14))
    for yy in (base - h * 0.35, base - h * 0.7):
        c.drawLine(x - 52, yy, x + 52, yy, P("#e0e0e0", stroke=10))
    rrect(c, x - 60, base - h - 16, x + 60, base - h + 4, 6, P("#e14b3c"))
