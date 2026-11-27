"""Kurzgesagt-like flat vector toolkit on Skia: gradients, glows, rim-lit rounded characters, captions, audio."""
import math, os, json, subprocess, random
import numpy as np
import skia
import soundfile as sf

W, H, FPS = 1080, 1920, 60
POPPINS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
_TF = {}


def hexc(h, a=255):
    if isinstance(h, tuple):
        r, g, b = h[:3]
    else:
        h = h.lstrip("#"); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.ColorSetARGB(int(max(0, min(255, a))), r, g, b)


def rgb(h):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def lerpc(a, b, t):
    a, b = rgb(a) if isinstance(a, str) else a, rgb(b) if isinstance(b, str) else b
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def eio(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def P(color="#ffffff", a=255, blur=0, stroke=0, shader=None, blend=None):
    p = skia.Paint(AntiAlias=True, Color=hexc(color, a))
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if shader is not None:
        p.setShader(shader)
    if blend == "plus":
        p.setBlendMode(skia.BlendMode.kPlus)
    elif blend == "screen":
        p.setBlendMode(skia.BlendMode.kScreen)
    elif blend == "multiply":
        p.setBlendMode(skia.BlendMode.kMultiply)
    return p


def lin(x0, y0, x1, y1, stops):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [hexc(c, a) for _, c, a in stops], [s for s, _, _ in stops])


def rad(x, y, r, stops):
    return skia.GradientShader.MakeRadial((x, y), max(r, 1), [hexc(c, a) for _, c, a in stops], [s for s, _, _ in stops])


def rect(c, l, t, r, b, paint):
    c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), paint)


def rrect(c, l, t, r, b, rad_, paint):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, t, r, b), rad_, rad_), paint)


def circle(c, x, y, r, paint):
    c.drawCircle(x, y, r, paint)


def oval(c, x, y, rx, ry, paint):
    c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), paint)


def poly(pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def smooth(pts, close=True, k=0.5):
    """Closed (or open) smooth curve through points (Catmull-Rom -> cubic)."""
    n = len(pts)
    p = skia.Path(); p.moveTo(*pts[0])
    rng_ = range(n) if close else range(n - 1)
    for i in rng_:
        p0 = pts[(i - 1) % n] if close or i > 0 else pts[i]
        p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if close or i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3)
        p.cubicTo(*c1, *c2, *p2)
    if close:
        p.close()
    return p


def glow(c, x, y, r, color, a=255, blend="plus"):
    c.drawCircle(x, y, r, P(shader=rad(x, y, r, [(0, color, a), (0.35, color, a * 0.45), (1, color, 0)]), blend=blend))


def font(size, path=POPPINS):
    if path not in _TF:
        _TF[path] = skia.Typeface.MakeFromFile(path)
    return skia.Font(_TF[path], size)


def vignette(c, k=0.55):
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, H * 0.72, [(0, "#000000", 0), (0.6, "#000000", 0), (1, "#000000", 255 * k)])))


class Cam:
    """Layered parallax camera: depth 0 = fixed, 1 = full camera move."""
    def __init__(self, c):
        self.c = c; self.x = 0; self.y = 0; self.z = 1.0; self.rot = 0.0; self.fx = W / 2; self.fy = H / 2

    def push(self, depth=1.0):
        c = self.c; c.save()
        z = 1 + (self.z - 1) * depth
        c.translate(self.fx, self.fy)
        c.rotate(self.rot * depth)
        c.scale(z, z)
        c.translate(-self.fx - self.x * depth, -self.fy - self.y * depth)

    def pop(self):
        self.c.restore()


# ================================================================ character
def _ik(sx, sy, tx, ty, a, b, bend):
    dx, dy = tx - sx, ty - sy
    d = max(min(math.hypot(dx, dy), a + b - 1e-3), abs(a - b) + 1e-3)
    ang = math.atan2(dy, dx)
    cosA = (a * a + d * d - b * b) / (2 * a * d)
    A = math.acos(max(-1, min(1, cosA)))
    e = ang + A * bend
    return sx + a * math.cos(e), sy + a * math.sin(e)


DEF = dict(skin="#f3c6a5", skin_d="#d9a184", hair="#2b1f2e", body="#5b7bd5", body_d="#3f5bb0", pants="#2b2f4a", shoe="#1b1d2e",
           rim="#ffd27a", rim2=None, light=-1, look=0.0, eyes="open", mouth="none", lean=0.0, tilt=0.0, breath=0.0,
           hL=(-1.25, 3.0), hR=(1.25, 3.0), fL=(-0.5, 5.6), fR=(0.5, 5.6), legs=True, blink=False, hy=0.0, pupil=1.0, long_hair=False)


def person(c, x, y, s, **kw):
    """Rounded flat person. (x, y) = head centre, s = head radius in px. Limb targets in head units relative to head centre."""
    p = dict(DEF); p.update(kw)
    L = p["light"]
    c.save()
    c.translate(x, y + p["hy"] * s)
    c.rotate(p["lean"])
    c.scale(s, s)
    br = 1 + p["breath"]
    # ground shadow handled by scene
    # legs
    if p["legs"]:
        for side, f in ((-1, p["fL"]), (1, p["fR"])):
            hx, hy = 0.42 * side, 3.25
            kx, ky = _ik(hx, hy, f[0], f[1], 1.25, 1.25, -side * 0.9 if side < 0 else side * 0.9)
            pp = P(p["pants"], stroke=0.52)
            path = poly([(hx, hy), (kx, ky), (f[0], f[1])], close=False)
            c.drawPath(path, pp)
            rrect(c, f[0] - 0.28 + 0.12 * side, f[1] - 0.12, f[0] + 0.32 + 0.12 * side, f[1] + 0.2, 0.14, P(p["shoe"]))
    # torso
    c.save()
    c.scale(1, br)
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.98, 1.02, 0.98, 3.45), 0.72, 0.72))
    c.drawPath(body, P(p["body"]))
    c.save(); c.clipPath(body, doAntiAlias=True)
    if L < 0:
        rrect(c, 0.18, 0.8, 1.4, 3.7, 0.6, P(p["body_d"]))
    else:
        rrect(c, -1.4, 0.8, -0.18, 3.7, 0.6, P(p["body_d"]))
    # zipper / collar detail
    c.drawPath(poly([(-0.3, 1.02), (0, 1.4), (0.3, 1.02)]), P(p["body_d"]))
    c.drawLine(0, 1.4, 0, 3.3, P(p["body_d"], stroke=0.06))
    # rim lights
    rim = skia.Path(); rim.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.98, 1.02, 0.98, 3.45), 0.72, 0.72))
    c.translate(-0.09 * L, 0.0)
    c.drawPath(rim, P(p["rim"], 0, ))
    c.restore()
    _rim_body(c, p)
    c.restore()
    # arms
    for side, hnd in ((-1, p["hL"]), (1, p["hR"])):
        sx_, sy_ = 0.78 * side, 1.5 * br
        ex, ey = _ik(sx_, sy_, hnd[0], hnd[1], 1.08, 1.02, side * 0.95)
        col = p["body"] if side != -L else p["body_d"]
        c.drawPath(poly([(sx_, sy_), (ex, ey), (hnd[0], hnd[1])], close=False), P(col, stroke=0.46))
        circle(c, hnd[0], hnd[1], 0.24, P(p["skin"]))
    # head
    c.save()
    c.rotate(p["tilt"])
    head = skia.Path(); head.addCircle(0, 0, 1.0)
    if p["long_hair"]:
        c.drawPath(smooth([(-1.08, -0.3), (-1.18, 0.9), (-0.9, 1.5), (0.9, 1.5), (1.18, 0.9), (1.08, -0.3), (0, -1.15)]), P(p["hair"]))
    c.drawPath(head, P(p["skin"]))
    c.save(); c.clipPath(head, doAntiAlias=True)
    circle(c, 0.55 * -L * -1 if False else 0.5 * (1 if L < 0 else -1), 0.25, 1.05, P(p["skin_d"]))
    circle(c, -0.18 * (1 if L < 0 else -1), -0.12, 1.0, P(p["skin"]))
    c.restore()
    # hair cap (drawn over the head outline so it reads as volume)
    lk = p["look"]
    c.drawPath(smooth([(-1.1, 0.12), (-1.16, -0.55), (-0.75, -1.1), (0.0, -1.24), (0.75, -1.1), (1.16, -0.55), (1.1, 0.12),
                       (0.92, -0.2), (0.55 - 0.08 * lk, -0.42), (0.05 - 0.1 * lk, -0.5), (-0.45 - 0.1 * lk, -0.4), (-0.88, -0.18)], k=0.55), P(p["hair"]))
    hl = skia.Path(); hl.addArc(skia.Rect.MakeLTRB(-0.95, -1.12, 0.95, 0.4), 205, 60)
    c.drawPath(hl, P("#ffffff", 40, stroke=0.12))
    _rim_head(c, p)
    # face
    ex = 0.36; ox = 0.3 * lk; oy = 0.1
    eyes = p["eyes"]
    if p["blink"]:
        eyes = "closed"
    for side in (-1, 1):
        cx_ = side * ex + ox
        if eyes == "closed":
            c.drawLine(cx_ - 0.13, oy + 0.02, cx_ + 0.13, oy + 0.02, P("#2a1b22", stroke=0.07))
        else:
            big = 1.25 if eyes == "wide" else 1.0
            oval(c, cx_, oy, 0.15 * big, 0.18 * big, P("#ffffff"))
            pr = (0.075 if eyes == "wide" else 0.1) * p["pupil"]
            circle(c, cx_ + 0.06 * lk, oy + 0.01, pr, P("#1c1220"))
            if eyes == "tired":
                rect(c, cx_ - 0.2, oy - 0.25, cx_ + 0.2, oy - 0.04, P(p["skin"]))
    m = p["mouth"]
    mx, my = ox * 0.9, 0.52
    if m == "o":
        oval(c, mx, my, 0.1, 0.13, P("#4a1f2a"))
    elif m == "flat":
        c.drawLine(mx - 0.12, my, mx + 0.12, my, P("#4a1f2a", stroke=0.06))
    elif m == "smile":
        p_ = skia.Path(); p_.addArc(skia.Rect.MakeLTRB(mx - 0.16, my - 0.16, mx + 0.16, my + 0.08), 20, 140)
        c.drawPath(p_, P("#4a1f2a", stroke=0.06))
    c.restore()
    c.restore()


def _rim_body(c, p):
    L = p["light"]
    path = skia.Path()
    x0 = -0.98 if L < 0 else 0.98
    path.addArc(skia.Rect.MakeLTRB(-0.98, 1.02, 0.98, 2.6), 180 if L < 0 else 270, 90)
    c.drawLine(x0, 1.7, x0, 3.0, P(p["rim"], 200, stroke=0.08))
    c.drawPath(path, P(p["rim"], 200, stroke=0.08))
    if p.get("rim2"):
        x1 = -x0
        c.drawLine(x1, 1.7, x1, 3.0, P(p["rim2"], 170, stroke=0.07))


def _rim_head(c, p):
    L = p["light"]
    a0 = 120 if L < 0 else -60
    path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(-1, -1, 1, 1), a0 + 20, 110)
    c.drawPath(path, P(p["rim"], 210, stroke=0.09))
    if p.get("rim2"):
        path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(-1, -1, 1, 1), (a0 + 200) % 360, 90)
        c.drawPath(path, P(p["rim2"], 170, stroke=0.08))


# ================================================================ captions
def captions(c, words, t, accent="#ffd84d", y=1470, size=76, per=3):
    """words: [(text, start, end)] for the whole clip; shows 3-word groups, active word in accent with a pop."""
    groups = [words[i:i + per] for i in range(0, len(words), per)]
    cur = None
    for g in groups:
        if t >= g[0][1] - 0.08:
            cur = g
    if cur is None or t > cur[-1][2] + 0.6:
        return
    f = font(size)
    sp = f.measureText(" ") + size * 0.12
    widths = [f.measureText(w) for w, _, _ in cur]
    tot = sum(widths) + sp * (len(cur) - 1)
    if tot > W - 140:
        size = size * (W - 140) / tot
        f = font(size)
        sp = f.measureText(" ") + size * 0.12
        widths = [f.measureText(w) for w, _, _ in cur]
        tot = sum(widths) + sp * (len(cur) - 1)
    x = W / 2 - tot / 2
    a_in = ease((t - cur[0][1] + 0.08) / 0.15)
    for (w, s0, e0), wd in zip(cur, widths):
        active = s0 - 0.02 <= t < e0 - 0.02
        sc = 1.0 + (0.06 * math.exp(-(t - s0) * 9) if active and t > s0 else 0)
        c.save()
        c.translate(x + wd / 2, y - 8 * (1 - a_in))
        c.scale(sc, sc)
        c.drawString(w, -wd / 2 + 3, 5, f, P("#000000", 170 * a_in, blur=7))
        c.drawString(w, -wd / 2, 0, f, P("#0b1020", 110 * a_in, stroke=6))
        c.drawString(w, -wd / 2, 0, f, P(accent if active else "#ffffff", 255 * a_in))
        c.restore()
        x += wd + sp


# ================================================================ audio
def tts(lines, voice, speed, outdir):
    os.makedirs(outdir, exist_ok=True)
    mp = f"{outdir}/tts.json"
    key = [voice, speed] + lines
    if os.path.exists(mp) and json.load(open(mp))["key"] == key:
        m = json.load(open(mp)); return m
    from kokoro_onnx import Kokoro
    K = Kokoro("/home/claude/tts/kokoro-v1.0.int8.onnx", "/home/claude/tts/voices-v1.0.bin")
    lang = "en-gb" if voice.startswith("b") else "en-us"
    segs = []
    for i, txt in enumerate(lines):
        s, sr = K.create(txt, voice=voice, speed=speed, lang=lang)
        s = np.asarray(s, np.float32)
        idx = np.where(np.abs(s) > 0.012 * np.abs(s).max())[0]
        s = s[max(idx[0] - int(0.02 * sr), 0): idx[-1] + int(0.06 * sr)]
        sf.write(f"{outdir}/seg{i}.wav", s, sr)
        segs.append(len(s) / sr)
    m = {"key": key, "durs": segs, "sr": sr}
    json.dump(m, open(mp, "w"))
    return m


def timeline(lines, caps, m, lead=0.35, gaps=None, tail=0.6):
    gaps = gaps or [0.3] * len(lines)
    t = lead; starts = []
    for i, d in enumerate(m["durs"]):
        starts.append(t); t += d + (gaps[i] if i < len(lines) - 1 else 0)
    total = t + tail
    words = []
    for cap, t0, d in zip(caps, starts, m["durs"]):
        ws = cap.split(); wt = [len(w) + 1.5 for w in ws]
        acc = t0
        for w, x in zip(ws, wt):
            words.append((w, acc, acc + d * x / sum(wt))); acc += d * x / sum(wt)
    return starts, total, words


def mixdown(outdir, starts, total, m, sfx_fn=None, voice_gain=1.0):
    sr = m["sr"]; N = int(total * sr)
    v = np.zeros(N, np.float32)
    for i, t0 in enumerate(starts):
        s, _ = sf.read(f"{outdir}/seg{i}.wav"); s = s.astype(np.float32)
        i0 = int(t0 * sr); v[i0:i0 + len(s)] += s[:N - i0]
    v = v / max(np.abs(v).max(), 1e-6) * 0.85 * voice_gain
    fx = np.zeros(N, np.float32)
    if sfx_fn:
        sfx_fn(fx, sr, np.random.default_rng(1))
    mix = v + fx
    mix /= max(np.abs(mix).max(), 1e-6) / 0.92
    sf.write(f"{outdir}/mix.wav", mix, sr)


def add(buf, sig, t, sr, g=1.0):
    i0 = int(t * sr)
    if i0 >= len(buf):
        return
    n = min(len(sig), len(buf) - i0)
    buf[i0:i0 + n] += sig[:n] * g


# ================================================================ render loop
def render(name, draw, total, outdir, final, stills=None):
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    if stills:
        for t in stills:
            c.clear(skia.ColorBLACK); draw(c, t)
            img = surf.makeImageSnapshot()
            img.save(f"{outdir}/still_{t:.2f}.png", skia.kPNG)
        return
    n = int(round(total * FPS))
    tmp = f"{outdir}/v.tmp.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        c.clear(skia.ColorBLACK)
        draw(c, i / FPS)
        arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        pr.stdin.write(arr.tobytes())
    pr.stdin.close(); pr.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", f"{outdir}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(tmp)
