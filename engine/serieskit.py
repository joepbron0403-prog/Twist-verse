"""Series parts (A/B vote card, PART x/3 tag) on top of the tale engine."""
import sys, subprocess
from talekit import *
import talekit


class SeriesTale(Tale):
    def timeline(self):
        super().timeline()
        self.TOTAL = self.CARD_T + 2.9
        last = self.order[-1]
        self.span[last] = (self.span[last][0], self.TOTAL)

    def tag(self, c, t):
        if t < self.HD:
            return
        f = font(30); f2 = font(24)
        rrect(c, 40, 70, 330, 160, 22, P("#030712", 150))
        c.drawString("PART", 62, 112, f, P("#ffffff")); c.drawString(self.m.PART, 62 + f.measureText("PART "), 112, f, P(self.acc))
        c.drawString(self.m.TITLE.upper(), 62, 144, f2, P("#cfe0ff", 220))

    def card(self, c, t):
        u = t - self.CARD_T
        if u < 0:
            return
        a = eio(u / 0.25)
        rect(c, 0, 0, W, H, P("#010409", 140 * a))
        f = font(96); y0 = 640 - 30 * (1 - a)
        q1, q2 = self.m.QUESTION
        wq = f.measureText(q1 + " " + q2); x = W / 2 - wq / 2
        c.drawString(q1, x, y0, f, P("#ffffff", 255 * a)); c.drawString(q2, x + f.measureText(q1 + " "), y0, f, P(self.acc, 255 * a))
        for i, (k, txt) in enumerate(self.m.CHOICES):
            b = eio((u - 0.12 - i * 0.1) / 0.25)
            yy = 760 + i * 150
            rrect(c, 120, yy, W - 120, yy + 116, 58, P("#0b1a33", 230 * b)); rrect(c, 120, yy, W - 120, yy + 116, 58, P(self.acc, 200 * b, stroke=4))
            circle(c, 188, yy + 58, 38, P(self.acc, 255 * b))
            fk = font(48); c.drawString(k, 188 - fk.measureText(k) / 2, yy + 75, fk, P("#06101f", 255 * b))
            ft = font(46); c.drawString(txt, 250, yy + 74, ft, P("#ffffff", 255 * b))
        b = eio((u - 0.4) / 0.3)
        f3 = font(66); s1 = "COMMENT A OR B"; c.drawString(s1, W / 2 - f3.measureText(s1) / 2, 1150, f3, P("#ffffff", 255 * b))
        f4 = font(32); s2 = self.m.NEXT; c.drawString(s2, W / 2 - f4.measureText(s2) / 2, 1210, f4, P(self.acc, 230 * b))


def smain(mod):
    talekit.Tale = SeriesTale
    T = SeriesTale(mod)
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "info":
        print(T.slug, round(T.TOTAL, 2), {k: (round(a, 1), round(b, 1)) for k, (a, b) in T.span.items()})
    elif cmd == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [0.8, T.HD - 0.3] + [T.span[k][0] + (T.span[k][1] - T.span[k][0]) * 0.6 for k in T.order[:-1]] + [T.span[T.order[-1]][0] + 2, T.CARD_T + 1.5]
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
