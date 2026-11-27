import sys, math
from talekit import *

SLUG, TITLE, PAL = "t05_dock", "The Lady Under the Dock", "dawn"
LINES = [
    (0, "Every morning at the lake house, your little brother sits on the end of the dock.", "EVERY MORNING AT THE LAKE HOUSE, YOUR LITTLE BROTHER SITS ON THE END OF THE DOCK."),
    (0, "He dangles his feet in the water. And he waves. At the water.", "HE DANGLES HIS FEET IN THE WATER. AND HE WAVES. AT THE WATER."),
    (1, "Today you finally ask him who he's waving at.", "TODAY YOU FINALLY ASK HIM WHO HE'S WAVING AT."),
    (1, "The lady. The lady who lives under the dock.", "\"THE LADY. THE LADY WHO LIVES UNDER THE DOCK.\"", "kid"),
    (2, "You laugh. You kneel down and look between the boards.", "YOU LAUGH. YOU KNEEL DOWN AND LOOK BETWEEN THE BOARDS."),
    (2, "A pale face is looking back up at you. Smiling.", "A PALE FACE IS LOOKING BACK UP AT YOU. SMILING."),
    (3, "She says it's your turn today.", "\"SHE SAYS IT'S YOUR TURN TODAY.\"", "kid"),
    (3, "Then something cold wraps around your ankle.", "THEN SOMETHING COLD WRAPS AROUND YOUR ANKLE."),
]
QUESTION = "WOULD YOU KICK FREE, OR LOOK DOWN?"
WL = 1000


def brother(c, x, t, wave=True, look=0.6):
    k = math.sin(t * 2)
    person(c, x, WL - 60 - 3.25 * 30, 30, light=1, rim="#ffd8a8", body="#f2a541", body_d="#c97d22", pants="#3a6ea8", shoe="#f0c8a8", hair="#6b3a20",
           hL=(-1.3, 3.3), hR=(1.6, 1.0 + 0.6 * math.sin(t * 6)) if wave else (1.3, 3.3), fL=(-0.5 + 0.2 * k, 5.6), fR=(0.5 - 0.2 * k, 5.6),
           legs=True, look=look, eyes="open", mouth="smile")


def s0(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 520, 1050; cam.z = 1.05 + 0.12 * eio(tl / 9); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, WL - 60, 80), birds=True)
    cam.push(0.85); dock(c, WL); cam.pop()
    cam.push(1.0)
    brother(c, 540, t)
    dock_top(c, WL)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.4, cx=545, tint=55)


def s1(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 470, 960; cam.z = 1.25 + 0.1 * eio(tl / 8); cam.y = 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, WL - 60, 80), birds=True)
    cam.push(0.85); dock(c, WL); cam.pop()
    cam.push(1.0)
    brother(c, 540, t, wave=t < T.ls(3), look=-0.6 if t > T.ls(3) - 0.5 else 0.6)
    person(c, 330, WL - 70 - 5.65 * 50, 50, **you_kw(light=1, rim="#ffd8a8"), legs=True, hL=(-1.2, 3.0), hR=(1.2, 3.0), look=0.6,
           eyes="open", mouth="smile" if t < T.ls(3) else "none")
    dock_top(c, WL)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.3, cx=545, tint=55)


def s2(c, tl, t, T):
    cam = Cam(c); cam.fx, cam.fy = 400, 1150; cam.z = 1.2 + 0.2 * eio(tl / 7); cam.y = 6 * math.sin(t * 0.3) + 140 * eio((t - T.ls(5)) / 1.5)
    backdrop(c, cam, T.pal, t, WL, sun=(800, WL - 60, 80))
    cam.push(0.85)
    dock(c, WL)
    q = eio((t - T.ls(5) + 0.4) / 1.2)
    pale_face(c, 380, WL + 180, 66, smile=True, a=255 * q, hair="#141a1c")
    depth_fog(c, T.pal, WL + 260, H + 300, 140)
    cam.pop()
    cam.push(1.0)
    person(c, 380, WL - 70 - 4.2 * 50, 50, **you_kw(light=1, rim="#ffd8a8"), legs=True, hL=(-1.4, 4.0), hR=(1.4, 4.0), fL=(-0.9, 4.6), fR=(0.9, 4.6),
           look=0.0, tilt=14, eyes="wide" if q > 0.3 else "open", mouth="o" if q > 0.5 else "smile")
    dock_top(c, WL)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.1, tint=55)


def s3(c, tl, t, T):
    grab = T.ev(7, 0.5)
    cam = Cam(c); cam.fx, cam.fy = 470, 1150; cam.z = 1.2 + 0.15 * eio(tl / 6); cam.y = 120 * eio((t - grab + 0.6) / 1.0) + 6 * math.sin(t * 0.3)
    backdrop(c, cam, T.pal, t, WL, sun=(800, WL - 60, 80))
    cam.push(0.85)
    dock(c, WL)
    g = eio((t - grab + 1.2) / 1.2)
    pale_hand(c, 470 + 10, WL + 380 - 180 * g, -10, 1.0, 255, arm=400)
    depth_fog(c, T.pal, WL + 320, H + 300, 140)
    cam.pop()
    cam.push(1.0)
    brother(c, 620, t, wave=True, look=-0.6)
    jolt = math.exp(-(t - grab) * 6) if t > grab else 0
    person(c, 470, WL - 60 - 3.25 * 50, 50, **you_kw(light=1, rim="#ffd8a8"), legs=True, hL=(-1.3, 3.3), hR=(1.3, 3.3),
           fL=(-0.4, 5.7 + 0.4 * jolt), fR=(0.5, 5.6), eyes="wide" if t > grab else "open", mouth="o" if t > grab else "none", look=-0.2, hy=0.2 * jolt)
    dock_top(c, WL)
    cam.pop()
    water_front(c, cam, T.pal, t, WL, disturb=0.6 * jolt, cx=470, tint=55)


SCENES = {0: s0, 1: s1, 2: s2, 3: s3}


def SFX(T):
    return [("hum", T.ls(5)), ("splash", T.ev(7, 0.5)), ("swell", T.ev(7, 0.3))]


if __name__ == "__main__":
    main(sys.modules[__name__])
