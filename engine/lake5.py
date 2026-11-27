"""Five split-view 'lake style' samples, each with an af_heart voice variant.  usage: python3 lake5.py <1-5> [still t,t]"""
import sys, math, random
import numpy as np
from kz import *
from lakekit import *
from scipy.signal import butter, sosfilt, lfilter


def lap_noise(N, sr, rng, g=0.05):
    x = np.arange(N) / sr
    return sosfilt(butter(2, [200, 900], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * x)) ** 2 * g


# ================================================================ 1  THE LAKE (dusk)  - V1
class Lake:
    name, vkey, pal = "lake_dusk", "V1", "dusk"
    lines = ["The lake is perfectly still.", "Then something huge", "swims right under your boat."]
    caps = ["THE LAKE IS PERFECTLY STILL.", "THEN SOMETHING HUGE", "SWIMS RIGHT UNDER YOUR BOAT."]
    gaps, tail, WL = [0.4, 0.1], 1.1, 930

    def setup(self):
        self.C0, self.C1 = self.ST[1] - 0.4, self.TOTAL + 0.2
        r = random.Random(2)
        self.fish = [(r.uniform(0, 1), r.uniform(1080, 1260), r.uniform(0.7, 1.2)) for _ in range(9)]

    def draw(self, c, t):
        pal = PALS[self.pal]; WL = self.WL
        cx = -1150 + 2700 * (t - self.C0) / (self.C1 - self.C0)
        near = max(0.0, 1 - abs(cx + 300 - 560) / 650) if t > self.C0 else 0.0
        rock = 2.0 * math.sin(t * 1.3) + 6 * near * math.sin(t * 5)
        cam = Cam(c); cam.z = 1.0 + 0.1 * eio(t / self.TOTAL); cam.fx, cam.fy = 560, 980
        cam.x = 10 * math.sin(t * 0.4); cam.y = 8 * math.sin(t * 0.33) + 50 * eio((t - self.C0) / 2.4)
        cam.push(0.35); sky(c, pal, t, WL, sun=(540, WL + 12, 95), birds=True); land(c, pal, WL, t); cam.pop()
        cam.push(0.8)
        under(c, pal, t, WL)
        for x0, y0, sc in self.fish:
            x = (x0 * 1400 + 90 * t * sc) % 1400 - 160
            if t > self.C0:
                x += 300 * eio((t - self.C0 - 0.8) / 0.8)
                y0 -= 60 * eio((t - self.C0 - 0.8) / 0.8)
            c.save(); c.translate(x, y0 + 10 * math.sin(t * 2 + x0 * 9)); c.scale(sc, sc)
            oval(c, 0, 0, 34, 13, P("#f6b36b")); oval(c, 4, -3, 22, 5, P("#ffd8a8", 160))
            c.drawPath(poly([(-30, 0), (-52, -14 + 4 * math.sin(t * 12)), (-52, 14 + 4 * math.sin(t * 12))]), P("#e8965a"))
            circle(c, 18, -3, 3.5, P("#1b1020")); c.restore()
        if t > self.C0 - 0.5:
            creature(c, cx, 1540, t, fog=(pal["fog"], 70))
        depth_fog(c, pal, 1300, H + 100, 120)
        cam.pop()
        cam.push(1.0)
        boat(c, 560, WL + 8, rock, t, row=1 - eio((t - self.C0 - 0.4) / 0.6), look_down=eio((t - self.ST[2]) / 0.5),
             person_kw=dict(eyes="wide" if t > self.ST[1] + 0.3 else "open", mouth="o" if t > self.ST[2] else "none",
                            look=0.2 - 0.2 * eio((t - self.ST[2]) / 0.5), blink=(t < self.ST[1] and (t % 2.3) < 0.12)))
        cam.pop()
        cam.push(0.8)
        submerge(c, pal, WL + 30, 40)
        rays_and_motes(c, pal, t, WL)
        surface(c, pal, t, WL, disturb=near, cx=560)
        ripple_rings(c, 560, WL + 4, t, self.C0 + 1.3)
        cam.pop()

    def sfx(self, fx, sr, rng):
        fx += lap_noise(len(fx), sr, rng)
        L_ = len(fx) - int(self.C0 * sr); xx = np.arange(L_) / sr
        add(fx, sosfilt(butter(2, 70, "lowpass", fs=sr, output="sos"), rng.normal(0, 1, L_)) * np.sin(np.pi * np.clip(xx / (L_ / sr), 0, 1)) * 6, self.C0, sr, 0.3)
        for k in range(3):
            add(fx, np.sin(2 * np.pi * (1200 + 300 * k) * np.arange(int(0.12 * sr)) / sr) * np.exp(-np.arange(int(0.12 * sr)) / sr * 30), 0.6 + k * 0.9, sr, 0.015)


# ================================================================ 2  MIDNIGHT SWIM - V3
class Swim:
    name, vkey, pal = "night_swim", "V3", "night"
    lines = ["You're swimming alone at midnight.", "The water is calm.", "Below you, something opens its eyes."]
    caps = ["YOU'RE SWIMMING ALONE AT MIDNIGHT.", "THE WATER IS CALM.", "BELOW YOU, SOMETHING OPENS ITS EYES."]
    gaps, tail, WL = [0.35, 0.4], 1.2, 880

    def setup(self):
        self.EYE = self.ST[2] + self.m["durs"][2] * 0.6

    def draw(self, c, t):
        pal = PALS[self.pal]; WL = self.WL
        cam = Cam(c); cam.z = 1.0 + 0.12 * eio(t / self.TOTAL); cam.fx, cam.fy = 540, 1100
        cam.x = 8 * math.sin(t * 0.4); cam.y = 6 * math.sin(t * 0.3) + 90 * eio((t - self.ST[2]) / 2.5)
        cam.push(0.35); sky(c, pal, t, WL, sun=(780, 330, 70), stars=True, moon=True); land(c, pal, WL, t); cam.pop()
        # moon reflection
        cam.push(0.6)
        for i in range(7):
            y = WL + 8 + i * 12
            w_ = 60 - i * 6 + 10 * math.sin(t * 2 + i)
            rrect(c, 780 - w_, y, 780 + w_, y + 4, 2, P("#dfe8ff", 120 - i * 14))
        cam.pop()
        cam.push(0.85)
        under(c, pal, t, WL, reeds=False)
        # the thing below
        op = eio((t - self.EYE) / 0.8)
        rise = 70 * eio((t - self.EYE) / 2.5)
        hy = 1700 - rise
        oval(c, 540, hy + 60, 560, 260, P("#010509"))
        depth_fog(c, pal, 1250, H + 100, 110)
        for ex in (380, 700):
            glow(c, ex, hy, 150 * op + 1, "#d8fff1", 150 * op)
            oval(c, ex, hy, 62, 40 * op + 0.5, P("#e8fff6"))
            oval(c, ex + 6, hy, 9, 34 * op + 0.5, P("#03100c"))
        cam.pop()
        cam.push(1.0)
        bob = 10 * math.sin(t * 1.4)
        kick = math.sin(t * 2.4)
        look_down = eio((t - self.EYE - 0.3) / 0.6)
        bubbles(c, 560, WL + 120, t, n=5, spread=60, rate=0.6)
        person(c, 540, WL - 42 + bob, 58, light=1, rim="#bcd6ff", rim2="#7fe3ff", body="#e05a7a", body_d="#b23d5c", pants="#2b3f7a", shoe="#f0c8a8",
               hL=(-2.4 + 0.3 * math.sin(t * 2), 1.7 + 0.2 * math.cos(t * 2)), hR=(2.4 - 0.3 * math.sin(t * 2), 1.7 + 0.2 * math.cos(t * 2)),
               fL=(-0.7 + 0.25 * kick, 5.5 - 0.3 * kick), fR=(0.7 - 0.25 * kick, 5.5 + 0.3 * kick), legs=True, long_hair=True, hair="#1c1426",
               eyes="wide" if t > self.EYE else "open", mouth="o" if t > self.EYE + 0.4 else "smile" if t < self.ST[1] + 0.5 else "none",
               tilt=12 * look_down, hy=0.3 * look_down, blink=(t < self.EYE and (t % 2.6) < 0.12))
        cam.pop()
        cam.push(0.85)
        submerge(c, pal, WL + 3, 85)
        rays_and_motes(c, pal, t, WL, n=4, strength=26)
        surface(c, pal, t, WL, disturb=0.4, cx=540)
        ripple_rings(c, 540, WL + 2, t, 0.2, n=3, col="#cfe0ff"); ripple_rings(c, 540, WL + 2, t, 2.4, n=3, col="#cfe0ff")
        cam.pop()

    def sfx(self, fx, sr, rng):
        fx += lap_noise(len(fx), sr, rng, 0.04)
        L_ = len(fx) - int(self.EYE * sr); xx = np.arange(L_) / sr
        add(fx, (np.sin(2 * np.pi * 46 * xx) + 0.5 * np.sin(2 * np.pi * 69 * xx)) * np.minimum(1, xx / 1.2), self.EYE, sr, 0.12)


# ================================================================ 3  THE DOCK (dawn) - V2
class Dock:
    name, vkey, pal = "dock_dawn", "V2", "dawn"
    lines = ["You dangle your feet off the dock.", "The water feels nice.", "Until something cold touches your ankle."]
    caps = ["YOU DANGLE YOUR FEET OFF THE DOCK.", "THE WATER FEELS NICE.", "UNTIL SOMETHING COLD TOUCHES YOUR ANKLE."]
    gaps, tail, WL = [0.35, 0.35], 1.2, 1000

    def setup(self):
        self.GRAB = self.ST[2] + self.m["durs"][2] * 0.78
        r = random.Random(6)
        self.arms = [(r.uniform(330, 720), r.uniform(0.2, 1.0), r.uniform(-0.6, 0.6)) for _ in range(5)]

    def draw(self, c, t):
        pal = PALS[self.pal]; WL = self.WL
        cam = Cam(c); cam.z = 1.0 + 0.12 * eio(t / self.TOTAL); cam.fx, cam.fy = 520, 1080
        cam.x = 10 * math.sin(t * 0.35); cam.y = 6 * math.sin(t * 0.3) + 60 * eio((t - self.ST[1]) / 3)
        cam.push(0.35)
        sky(c, pal, t, WL, sun=(800, WL - 60, 80), birds=True); land(c, pal, WL, t)
        for i, y in enumerate((WL - 110, WL - 60, WL - 20)):
            rrect(c, -200 + 60 * math.sin(t * 0.2 + i), y, W + 200, y + 46, 23, P("#fff3ea", 60, blur=14))
        cam.pop()
        cam.push(0.85)
        under(c, pal, t, WL)
        # pale arms rising
        for i, (ax, d0, lean) in enumerate(self.arms):
            g = eio((t - self.ST[1] - d0) / 2.2)
            if g <= 0:
                continue
            tipx = ax + (540 - ax) * 0.45 * g + 30 * math.sin(t * 1.2 + i)
            tipy = H + 60 - (H + 60 - (WL + 260 - 60 * i % 3)) * g
            if i == 0:
                gg = eio((t - self.GRAB + 1.0) / 1.0)
                tipx += (548 - tipx) * gg; tipy += (WL + 150 - tipy) * gg
            pth = smooth([(ax + lean * 200, H + 80), (ax + lean * 120 + 20 * math.sin(t + i), (H + tipy) / 2), (tipx, tipy)], close=False)
            c.drawPath(pth, P("#cfe0dc", 200, stroke=22))
            circle(c, tipx, tipy, 18, P("#dbe9e5"))
            for f in range(4):
                a = -2.3 + f * 0.45
                c.drawLine(tipx, tipy, tipx + 30 * math.cos(a), tipy + 30 * math.sin(a), P("#dbe9e5", stroke=7))
        depth_fog(c, pal, WL + 150, H + 100, 160)
        # pilings
        for px in (60, 300, 540):
            rect(c, px - 18, WL - 70, px + 18, H, P("#5a3b2a"))
            rect(c, px - 18, WL - 70, px - 6, H, P("#7a5238"))
        cam.pop()
        cam.push(1.0)
        swing = math.sin(t * 2.0) * (1 - eio((t - self.GRAB + 0.2) / 0.3))
        look_down = eio((t - self.GRAB) / 0.4)
        person(c, 540, WL - 60 - 3.25 * 50, 50, light=1, rim="#ffd8a8", rim2="#a9ecff", body="#5c8dd6", body_d="#3f6bb3", pants="#30355c", shoe="#f0c8a8",
               hL=(-1.3, 3.3), hR=(1.3, 3.3), fL=(-0.55 + 0.25 * swing, 5.6 - 0.25 * swing), fR=(0.55 - 0.25 * swing, 5.65 + 0.25 * swing),
               legs=True, long_hair=True, hair="#5a3420", eyes="wide" if t > self.GRAB else ("closed" if t < self.ST[1] + 1.2 and t > self.ST[1] else "open"),
               mouth="o" if t > self.GRAB else "smile", tilt=10 * look_down, hy=-0.3 * math.exp(-(t - self.GRAB) * 7) if t > self.GRAB else 0)
        # dock planks
        rrect(c, -60, WL - 70, 590, WL - 40, 6, P("#9a6a45"))
        for x in range(-60, 590, 70):
            c.drawLine(x, WL - 70, x, WL - 40, P("#7a5238", stroke=3))
        rect(c, -60, WL - 44, 590, WL - 36, P("#6a4430"))
        cam.pop()
        cam.push(0.85)
        submerge(c, pal, WL + 3, 55)
        rays_and_motes(c, pal, t, WL)
        surface(c, pal, t, WL, disturb=0.5 * swing, cx=545)
        cam.pop()

    def sfx(self, fx, sr, rng):
        fx += lap_noise(len(fx), sr, rng, 0.05)
        for k in range(5):
            n = int(0.1 * sr); xx = np.arange(n) / sr
            add(fx, np.sin(2 * np.pi * (2600 - 900 * xx * 10) * xx) * np.exp(-xx * 30), 0.5 + k * 0.7, sr, 0.012)
        n = int(1.5 * sr); xx = np.arange(n) / sr
        add(fx, np.sin(2 * np.pi * 220 * xx) * np.sin(2 * np.pi * 3 * xx) * np.exp(-xx * 2), self.GRAB, sr, 0.04)


# ================================================================ 4  ICE FISHING (winter) - V4
class Ice:
    name, vkey, pal = "ice_fishing", "V4", "winter"
    lines = ["You're ice fishing alone.", "Something tugs your line.", "Then it knocks on the ice."]
    caps = ["YOU'RE ICE FISHING ALONE.", "SOMETHING TUGS YOUR LINE.", "THEN IT KNOCKS ON THE ICE."]
    gaps, tail, WL = [0.35, 0.3], 1.3, 1020

    def setup(self):
        self.TUG = self.ST[1] + self.m["durs"][1] * 0.45
        self.KN = [self.ST[2] + self.m["durs"][2] * 0.55 + d for d in (0.0, 0.28, 0.56)]

    def draw(self, c, t):
        pal = PALS[self.pal]; WL = self.WL
        cam = Cam(c); cam.z = 1.0 + 0.12 * eio(t / self.TOTAL); cam.fx, cam.fy = 480, 1060
        cam.x = 8 * math.sin(t * 0.35); cam.y = 6 * math.sin(t * 0.3)
        for k in self.KN:
            if t > k:
                cam.y += 7 * math.exp(-(t - k) * 13) * math.sin((t - k) * 70)
        cam.push(0.35); sky(c, pal, t, WL - 30, sun=(820, 300, 60), stars=True, moon=True, snow=False); land(c, pal, WL - 30, t, snow=True); cam.pop()
        cam.push(0.85)
        under(c, pal, t, WL + 45, reeds=True)
        # figure under the ice
        g = eio((t - self.TUG + 0.3) / 2.4)
        fx_, fy_ = 380 + 40 * g, 1700 - 520 * g
        c.save(); c.translate(fx_, fy_)
        c.drawPath(smooth([(-70, 0), (-60, -180), (0, -230), (60, -180), (70, 0), (40, 260), (-40, 260)], k=0.5), P("#030d14"))
        circle(c, 0, -270, 62, P("#030d14"))
        for ex in (-22, 22):
            glow(c, ex, -275, 40, "#d6f6ff", 140 * g)
            circle(c, ex, -275, 6, P("#eafaff", 255 * g))
        c.restore()
        hand = eio((t - self.KN[0] + 0.25) / 0.25)
        if hand > 0:
            c.save(); c.translate(430, WL + 46 + 80 * (1 - hand))
            rrect(c, -34, 0, 34, 70, 26, P("#c9dbe0")); [rrect(c, -30 + i * 16, -40, -18 + i * 16, 10, 7, P("#c9dbe0")) for i in range(4)]
            c.restore()
            c.drawLine(fx_ + 40, fy_ - 150, 430, WL + 110 + 80 * (1 - hand), P("#030d14", stroke=26))
        depth_fog(c, pal, WL + 200, H + 100, 150)
        # line + lure
        sway = 20 * math.sin(t * 1.3)
        tug = math.exp(-(t - self.TUG) * 5) * math.sin((t - self.TUG) * 30) if t > self.TUG else 0
        ly = 1380 + 50 * tug + (90 if t > self.TUG + 0.4 else 0)
        c.drawLine(600, WL - 230 + 40 * abs(tug), 600 + sway, ly, P("#dfefff", 200, stroke=2))
        oval(c, 600 + sway, ly + 10, 9, 16, P("#ff6b5a"))
        cam.pop()
        cam.push(1.0)
        # ice slab
        rect(c, -300, WL - 30, W + 300, WL + 45, P(shader=lin(0, WL - 30, 0, WL + 45, [(0, "#f2fbff", 255), (0.3, "#cfe7f6", 255), (1, "#8fb7d4", 255)])))
        rect(c, -300, WL - 34, W + 300, WL - 24, P("#ffffff"))
        oval(c, 600, WL - 29, 50, 11, P("#bcd6ea"))
        oval(c, 600, WL - 28, 42, 8, P("#0a2a3a"))
        cr = eio((t - self.KN[1]) / 0.4)
        if cr > 0:
            for a in (-0.4, 0.5, 2.8, 3.6):
                c.drawLine(430, WL + 10, 430 + 220 * cr * math.cos(a), WL + 10 + 25 * cr * math.sin(a), P("#ffffff", 230, stroke=3))
        # you on a bucket
        rrect(c, 380, WL - 130, 480, WL - 30, 10, P("#d65a4a"))
        rect(c, 376, WL - 136, 484, WL - 124, P("#b8483a"))
        startle = math.exp(-(t - self.KN[0]) * 7) if t > self.KN[0] else 0
        look_down = eio((t - self.KN[0] - 0.2) / 0.4)
        rod_tip = (720, WL - 330 + 40 * abs(tug))
        person(c, 430, WL - 130 - 3.25 * 52, 52, light=-1, rim="#dfe8ff", rim2="#ffb46b", body="#2f7d6d", body_d="#205a4f", pants="#3a3550", shoe="#2a2630",
               hL=(-0.5, 2.8), hR=(1.4, 2.4), fL=(-0.9, 5.7), fR=(0.6, 5.7), legs=True, hair="#3a2420",
               eyes="wide" if t > self.TUG else "open", mouth="o" if t > self.KN[0] else "none", look=0.5 - 0.5 * look_down,
               tilt=10 * look_down, hy=-0.25 * startle, blink=(t < self.TUG and (t % 2.4) < 0.12))
        c.drawPath(smooth([(430 + 1.4 * 52, WL - 130 - 3.25 * 52 + 2.4 * 52), (620, WL - 330 + 15 * abs(tug)), rod_tip], close=False), P("#3a2a20", stroke=6))
        c.drawLine(*rod_tip, 600, WL - 230 + 40 * abs(tug), P("#dfefff", 200, stroke=2))
        # beanie
        c.drawPath(smooth([(430 - 58, WL - 130 - 3.25 * 52 - 10), (430, WL - 130 - 3.25 * 52 - 82), (430 + 58, WL - 130 - 3.25 * 52 - 10)], k=0.35), P("#e04a5a"))
        circle(c, 430, WL - 130 - 3.25 * 52 - 80, 14, P("#ffffff"))
        cam.pop()
        cam.push(0.85)
        submerge(c, pal, WL + 45, 60)
        rays_and_motes(c, pal, t, WL + 45, n=4, strength=20)
        surface(c, pal, t, WL + 45, ice=True)
        cam.pop()
        sky_snow = True
        for x0, y0, r, ph in SNOW_P:
            x = (x0 * W + 30 * math.sin(t * 0.8 + ph)) % W
            y = (y0 * 1200 + t * 55 * r / 3) % 1200 - 100
            if y < WL - 30:
                circle(c, x, y, r, P("#ffffff", 210))
        for k in self.KN:
            a = t - k
            if 0 < a < 0.8:
                oval(c, 430, WL + 10, 40 + 300 * eio(a / 0.8), 12 + 40 * eio(a / 0.8), P("#ffffff", 150 * (1 - a / 0.8), stroke=5))

    def sfx(self, fx, sr, rng):
        N = len(fx)
        fx += sosfilt(butter(2, [300, 1200], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * 0.02
        for k in self.KN:
            n = int(0.35 * sr); xx = np.arange(n) / sr
            add(fx, (np.sin(2 * np.pi * 80 * xx) + sosfilt(butter(2, 400, "lowpass", fs=sr, output="sos"), rng.normal(0, 1, n))) * np.exp(-xx * 18), k, sr, 0.5)
        n = int(0.5 * sr); xx = np.arange(n) / sr
        add(fx, sosfilt(butter(2, [1500, 6000], "bandpass", fs=sr, output="sos"), rng.normal(0, 1, n)) * np.exp(-xx * 9), self.KN[1], sr, 0.12)
        n = int(0.3 * sr); xx = np.arange(n) / sr
        add(fx, np.sin(2 * np.pi * 900 * xx * (1 + xx)) * np.exp(-xx * 12), self.TUG, sr, 0.03)


# ================================================================ 5  THE DIVE (day) - V5
class Dive:
    name, vkey, pal = "deep_dive", "V5", "day"
    lines = ["You're diving alone.", "Everything is quiet.", "Then a shadow passes beneath you."]
    caps = ["YOU'RE DIVING ALONE.", "EVERYTHING IS QUIET.", "THEN A SHADOW PASSES BENEATH YOU."]
    gaps, tail, WL = [0.4, 0.35], 1.4, 640

    def setup(self):
        self.S0 = self.ST[2] - 0.2
        self.S1 = self.TOTAL + 0.6

    def draw(self, c, t):
        pal = PALS[self.pal]; WL = self.WL
        sx = 1700 - 3300 * (t - self.S0) / (self.S1 - self.S0)
        under_k = max(0.0, 1 - abs(sx - 540) / 1300) if t > self.S0 else 0.0
        cam = Cam(c); cam.z = 1.0 + 0.1 * eio(t / self.TOTAL); cam.fx, cam.fy = 560, 1150
        cam.x = 10 * math.sin(t * 0.35); cam.y = 8 * math.sin(t * 0.3) + 60 * eio((t - self.S0) / 2.5)
        cam.push(0.35); sky(c, pal, t, WL, sun=(820, 250, 70)); land(c, pal, WL, t, ocean=True); cam.pop()
        cam.push(0.85)
        under(c, pal, t, WL, floor=False, reeds=False)
        # anchor rope + dive boat hull from below
        c.drawPath(smooth([(250, WL + 20), (270 + 20 * math.sin(t), 1100), (240, H + 50)], close=False), P("#d8c49a", 180, stroke=5))
        # the shadow
        if t > self.S0 - 0.5:
            creature(c, sx, 1720, t * 0.6, L=2600, col_top="#06243a", col_bot="#010a14", spots="#0e3b55", eye=False, fog=(pal["fog"], 90))
        depth_fog(c, pal, 1100, H + 100, 140)
        # small fish school around the diver
        for i in range(14):
            a = t * 0.6 + i * 0.45
            x = 760 + 170 * math.cos(a) * (1 + 0.6 * under_k); y = 1050 + 60 * math.sin(a * 1.3) - 120 * under_k
            c.save(); c.translate(x, y); c.scale(-1 if math.sin(a) > 0 else 1, 1)
            oval(c, 0, 0, 16, 6, P("#ffe27a")); c.drawPath(poly([(-14, 0), (-26, -7), (-26, 7)]), P("#ffcf4a")); c.restore()
        cam.pop()
        cam.push(1.0)
        rect(c, 120, WL - 50, 420, WL + 10, P("#f4f4f4")); c.drawPath(smooth([(120, WL + 10), (420, WL + 10), (380, WL + 60), (160, WL + 60)], k=0.2), P("#d6463c"))
        rect(c, 220, WL - 110, 330, WL - 50, P("#e6e6e6"))
        look_down = eio((t - self.S0 - 0.6) / 0.6)
        fl = math.sin(t * 1.1)
        dx, dy = 560, 1130 + 18 * fl
        c.save(); c.translate(dx, dy); c.rotate(-8 + 3 * fl)
        rrect(c, 58 - 0, 58 + 30, 58 + 50, 58 + 190, 22, P("#f2c12e"))
        person(c, 0, 0, 56, light=1, rim="#e6fdff", rim2="#7fe3ff", body="#1f2a3a", body_d="#121a26", pants="#1f2a3a", shoe="#f2c12e",
               hL=(-2.0, 2.6 + 0.2 * fl), hR=(1.8, 2.9 - 0.2 * fl), fL=(-0.6 + 0.3 * math.sin(t * 2), 5.7), fR=(0.6 - 0.3 * math.sin(t * 2), 5.6),
               legs=True, hair="#1f2a3a", eyes="wide" if t > self.S0 + 0.5 else "open", mouth="none",
               look=0.3 - 0.3 * look_down, tilt=12 * look_down)
        rrect(c, -50, -28, 50, 32, 16, P("#1b2330")); rrect(c, -42, -20, 42, 24, 12, P("#8fe7ff", 120))
        rrect(c, -36, -16, -6, -6, 5, P("#ffffff", 90))
        c.restore()
        bubbles(c, dx + 10, dy - 40, t, n=8, spread=30, rate=1.3 + 1.2 * under_k)
        cam.pop()
        cam.push(0.85)
        if under_k > 0:
            rect(c, -300, WL, W + 300, H + 300, P("#000814", 120 * under_k))
        submerge(c, pal, WL + 3, 45)
        rays_and_motes(c, pal, t, WL, n=8, strength=60)
        surface(c, pal, t, WL)
        cam.pop()

    def sfx(self, fx, sr, rng):
        N = len(fx); x = np.arange(N) / sr
        fx += sosfilt(butter(2, 200, "lowpass", fs=sr, output="sos"), rng.normal(0, 1, N)) * 0.08
        t0 = 0.2
        while t0 < N / sr:
            n = int(0.5 * sr); xx = np.arange(n) / sr
            add(fx, np.sin(2 * np.pi * (500 + 1500 * xx) * xx) * (rng.random(n) > 0.7) * np.exp(-xx * 6), t0, sr, 0.02)
            t0 += 2.2
        L_ = N - int(self.S0 * sr); xx = np.arange(L_) / sr
        add(fx, sosfilt(butter(2, 60, "lowpass", fs=sr, output="sos"), rng.normal(0, 1, L_)) * np.sin(np.pi * np.clip(xx / (L_ / sr), 0, 1)) * 7, self.S0, sr, 0.35)


SCENES = {1: Lake, 2: Swim, 3: Dock, 4: Ice, 5: Dive}


def run(n, stills=None):
    S = SCENES[n]()
    out = f"/home/claude/kz/l{n}_{S.name}"
    S.m = tts_variant(S.lines, S.vkey, out)
    S.ST, S.TOTAL, S.WORDS = timeline(S.lines, S.caps, S.m, gaps=S.gaps, tail=S.tail)
    S.setup()
    pal = PALS[S.pal]

    def draw(c, t):
        S.draw(c, t)
        vignette(c, 0.5)
        captions(c, S.WORDS, t, pal["acc"], y=470 if S.WL > 800 else 380)
        voice_label(c, S.vkey, t)

    if stills:
        render(S.name, draw, S.TOTAL, out, None, stills)
        return
    mixdown(out, S.ST, S.TOTAL, S.m, S.sfx)
    final = f"/home/claude/kz/Lake{n}_{S.name}_voice{S.vkey[1]}.mp4"
    render(S.name, draw, S.TOTAL, out, final)
    print("done", final, S.TOTAL)


if __name__ == "__main__":
    n = int(sys.argv[1])
    run(n, [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
