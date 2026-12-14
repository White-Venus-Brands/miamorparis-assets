# Perfume Facts Ep 2: why you can't smell your own perfume (nose blindness), hand-drawn, 12 Dec 2026
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
import sketch
from build_riya import eout, cam
from build_all import poof, walk
import pf_common as PC

GREYS = (150, 146, 138); RED_ = RED

def sniff_fig(p, x, t, sniff=True, eyes="dot", mouth=None, acc=("bun",)):
    a = ((-0.3, -0.2), (2.2, -2.6)) if sniff else ((-0.35, -0.2), (0.35, 0.2))
    return fig(p, x, 1460, 1.0, look=1, acc=acc, arms=a, eyes=eyes, mouth=mouth)

def qmark(p, x, y, u, size=90, col=INK):
    if u <= 0: return
    p.text((x, y - 20 * (1 - u)), "?", lambda s: MON(s, "ExtraBold"), size * eob(min(1, u)), col + (int(255 * min(1, u * 2)),))

def brain(p, x, y, s=1.0, col=(236, 200, 196)):
    pts = []
    for i in range(40):
        a = i / 40 * 6.283; r = (150 + 14 * math.sin(a * 9)) * s
        pts.append((x + r * 1.25 * math.cos(a), y + r * 0.9 * math.sin(a)))
    p.poly(pts, fill=col, col=INK, w=6)
    p.line([(x, y - 130 * s), (x + 10 * s, y), (x - 6 * s, y + 120 * s)], 4)
    for k in range(4):
        cx = x + (-110 + k * 70) * s
        p.line(p.bez((cx, y - 60 * s), (cx + 30 * s, y - 20 * s), (cx - 30 * s, y + 20 * s), (cx + 10 * s, y + 60 * s)), 3)

def big_nose(p, x, y, s=1.0):
    pts = [(x - 40 * s, y - 220 * s), (x + 10 * s, y - 60 * s), (x + 110 * s, y + 90 * s), (x + 70 * s, y + 140 * s), (x - 10 * s, y + 130 * s), (x - 60 * s, y + 150 * s), (x - 70 * s, y + 100 * s)]
    p.poly(pts, fill=(236, 214, 190), col=INK, w=7)
    p.circle((x + 20 * s, y + 118 * s), 16 * s, 4, INK, fill=(90, 70, 60))

def shades(p, x, y, s=1.0):
    for sx in (-1, 1):
        p.rrect(x + sx * 70 * s - 55 * s, y - 32 * s, x + sx * 70 * s + 55 * s, y + 32 * s, 20 * s, 4, INK, INK)
        p.line([(x + sx * 70 * s - 30 * s, y - 14 * s), (x + sx * 70 * s - 6 * s, y - 20 * s)], 4, WHITE + (180,))
    p.line([(x - 15 * s, y - 10 * s), (x + 15 * s, y - 10 * s)], 6)

def lift(p, t, people_eyes="bliss", fan=False, cough=False):
    p.rrect(250, 880, 830, 1460, 8, 7, INK, (238, 232, 218))
    p.rrect(470, 820, 610, 870, 8, 4, INK, WHITE); p.text((540, 845), "LIFT", lambda s: MON(s, "Bold"), 26, INK)
    for x, look, acc in ((360, 1, ("pony",)), (720, -1, ("hat",))):
        J = fig(p, x, 1440, 0.85, look=look, acc=acc, eyes=people_eyes, mouth="o" if people_eyes == "wide" else "smile",
                arms=((-0.35, -0.2), (2.4 if fan and look < 0 else 0.35, -2.9 if fan and look < 0 else 0.2)))
        if fan and look < 0:
            h = J["hands"][1]; sw = 0.4 * math.sin(t * 14)
            p.poly([h, (h[0] - 60 + 30 * sw, h[1] - 70), (h[0] + 10 + 30 * sw, h[1] - 90)], fill=GOLD + (200,), col=INK, w=3)
    J = fig(p, 540, 1440, 0.9, look=0, acc=("bun",), eyes="dot", mouth="smile")
    return J

def house(p, x, base, s=1.0, label=None, smelly=0.0, t=0):
    p.poly([(x - 150 * s, base - 200 * s), (x, base - 330 * s), (x + 150 * s, base - 200 * s)], fill=(214, 190, 150), col=INK, w=6)
    p.rrect(x - 130 * s, base - 200 * s, x + 130 * s, base, 4, 6, INK, (248, 244, 234))
    p.rrect(x - 30 * s, base - 110 * s, x + 30 * s, base, 4, 5, INK, (180, 140, 100))
    p.rrect(x - 105 * s, base - 170 * s, x - 55 * s, base - 120 * s, 3, 4, INK, (214, 230, 232))
    p.rrect(x + 55 * s, base - 170 * s, x + 105 * s, base - 120 * s, 3, 4, INK, (214, 230, 232))
    if label: p.text((x, base + 50), label, lambda s_: MON(s_, "ExtraBold"), 36, INK)
    if smelly > 0:
        for i in range(3):
            wisp(p, x - 60 + i * 60, base - 220 * s, x - 90 + i * 80, base - 520 * s, t, amp=24, w0=8, grow=smelly, phase=i)

def toast_smoke(p, x, y, t, g):
    for i in range(4):
        wisp(p, x - 30 + i * 20, y, x - 60 + i * 30, y - 380, t, amp=30, w0=14, grow=g, col=(110, 106, 100), phase=i)

def sprayer(p, x, t, count_t0, rate=0.32, maxn=9):
    n = 0 if t < count_t0 else min(maxn, 1 + int((t - count_t0) / rate))
    ph = 0 if t < count_t0 else ((t - count_t0) % rate) / rate
    J = fig(p, x, 1460, 1.0, look=1, acc=("bun",), arms=((-0.3, -0.2), (1.25, lerp(-2.4, -2.6, ss(ph * 3)))), eyes="dot" if n < 6 else "wide", mouth="smile")
    h = J["hands"][1]; top = bottle(p, h[0] + 10, h[1] + 34, 70, label=False)
    if n:
        rng = random.Random(n)
        for i in range(10 + n * 6):
            q = rng.uniform(0.2, 1); ang = rng.uniform(-2.6, -0.6); d = 30 + 260 * q * (0.3 + ph)
            p.dot((top[0] + math.cos(ang) * d, top[1] + math.sin(ang) * d * 0.7), 3, GOLD + (int(200 * (1 - q * 0.6)),))
    return n

def coffee_jar(p, x, y):
    p.rrect(x - 110, y - 160, x + 110, y + 60, 26, 6, INK, (240, 236, 228, 200))
    p.rrect(x - 120, y - 190, x + 120, y - 150, 10, 6, INK, (120, 90, 60))
    rng = random.Random(4)
    for i in range(28):
        bx, by = x + rng.uniform(-85, 85), y + rng.uniform(-110, 40)
        p.circle((bx, by), 14, 0, fill=(110, 70, 40)); p.line([(bx - 6, by - 8), (bx + 6, by + 8)], 2, (60, 36, 20))
    p.text((x, y + 110), "COFFEE", lambda s: MON(s, "Bold"), 30, INK)

def xmark(p, x, y, u, r=120):
    if u <= 0: return
    q1, q2 = ss(u * 2), ss(u * 2 - 1)
    p.line([(x - r, y - r), (x - r + 2 * r * q1, y - r + 2 * r * q1)], 16, RED_)
    if q2 > 0: p.line([(x + r, y - r), (x + r - 2 * r * q2, y - r + 2 * r * q2)], 16, RED_)

def tick(p, x, y, u, r=90):
    if u <= 0: return
    pts = [(x - r, y), (x - r * 0.3, y + r * 0.7), (x + r, y - r * 0.8)]
    q = ss(u); n = 2 if q < 0.5 else 3
    if q < 0.5: pts = [pts[0], (lerp(pts[0][0], pts[1][0], q * 2), lerp(pts[0][1], pts[1][1], q * 2))]
    else: pts = [pts[0], pts[1], (lerp(pts[1][0], pts[2][0], q * 2 - 1), lerp(pts[1][1], pts[2][1], q * 2 - 1))]
    p.line(pts, 16, (90, 140, 80))

def clock(p, x, y, t, r=80):
    p.circle((x, y), r, 6, INK, fill=WHITE)
    a = t * 4; p.line([(x, y), (x + r * 0.75 * math.sin(a), y - r * 0.75 * math.cos(a))], 6)
    p.line([(x, y), (x + r * 0.45 * math.sin(a / 12), y - r * 0.45 * math.cos(a / 12))], 8)

# ---------------- scenes ----------------
def s_hook(p, t, D):
    cam(p, 1.25); ground(p)
    t2 = 2.5 * BEAT
    if t < t2:
        J = sniff_fig(p, 470, t, sniff=t > 0.2, eyes="dot")
        qmark(p, 640, 1060, ss((t - 0.9) / 0.3))
        for i in range(3): wisp(p, 430 + i * 30, 1280, 380 + i * 40, 1000, t, amp=16, w0=6, grow=1, alpha=max(0, 1 - t / 1.2), phase=i)
    else:
        tt = t - t2
        brain(p, 540, 1140, 1.0)
        p.rrect(380, 1340, 700, 1440, 16, 6, INK, WHITE if tt < 0.35 else (240, 220, 216))
        p.text((540, 1390 + (6 if 0.3 < tt < 0.5 else 0)), "DELETE", lambda s: MON(s, "ExtraBold"), 44, RED_)
        if tt < 0.4: wisp(p, 540, 1000, 560, 860, t, amp=20, w0=8, grow=1)
        poof(p, 550, 920, 0.4, tt, 0.8)

def s_hook2(p, t, D):
    cam(p, 1.25); ground(p)
    t2 = 2.5 * BEAT
    if t < t2:
        J = fig(p, 470, 1460, 1.0, look=1, acc=("bun",), eyes="bliss", mouth="smile", arms=((-0.3, -0.2), (1.25, lerp(-2.4, -2.6, ss((t % 0.6) / 0.2)))))
        h = J["hands"][1]; top = bottle(p, h[0] + 10, h[1] + 34, 70, label=False, cap_col=GOLD)
        for i in range(4): sparkle(p, 380 + i * 70, 1040 - 30 * (i % 2), 18 * ss((t - 0.3 - i * 0.1) / 0.3), GOLD)
        for i in range(3): wisp(p, 450 + i * 30, 1280, 400 + i * 40, 1000, t, amp=16, w0=7, grow=1, phase=i)
    else:
        tt = t - t2
        sniff_fig(p, 470, t, sniff=True, eyes="dot")
        qmark(p, 640, 1060, ss((tt - 0.4) / 0.3))
        p.rrect(700, 880, 960, 980, 14, 5, INK, WHITE); p.text((830, 930), "1:00 PM", lambda s: MON(s, "Bold"), 40, INK)

def s_delete(p, t, D):
    p.k = 1.0
    brain(p, 540, 1140, 1.0)
    p.rrect(380, 1340, 700, 1440, 16, 6, INK, WHITE if t < 0.5 else (240, 220, 216))
    p.text((540, 1390 + (6 if 0.45 < t < 0.65 else 0)), "DELETE", lambda s: MON(s, "ExtraBold"), 44, RED_)
    if t < 0.55: wisp(p, 540, 1000, 560, 860, t, amp=20, w0=8, grow=1)
    poof(p, 550, 920, 0.55, t, 0.8)

def s_notice(p, t, D):
    cam(p, 1.1)
    lift(p, t, people_eyes="bliss")
    for x in (360, 720):
        for i in range(2):
            wisp(p, 540 + (-30 if x < 540 else 30), 1290 + i * 30, x + (34 if x < 540 else -34), 1225 + i * 8, t, amp=14, w0=6, grow=1, phase=i)
    for k, x in enumerate((330, 750)):
        q = ((t + k * 0.6) % 1.4) / 1.4
        heart(p, x, 960 - 60 * q, 20, RED_ + (int(255 * (1 - q)),), 4)

def s_lift(p, t, D):
    cam(p, 1.1)
    J = lift(p, t)
    for x in (360, 720):
        for i in range(2):
            wisp(p, 540 + (-30 if x < 540 else 30), 1290 + i * 30, x + (34 if x < 540 else -34), 1225 + i * 8, t, amp=14, w0=6, grow=ss((t - 0.3 - i * 0.2) / 0.8), phase=i)
    if t > 1.4:
        heart(p, 330, 940 - 30 * ((t - 1.4) % 1.2), 22, RED_ + (int(255 * (1 - ((t - 1.4) % 1.2) / 1.2)),), 4)
    qmark(p, 540, 980, ss((t - 1.0) / 0.3), 60)

def s_title(p, t, D):
    p.k = 1.0
    big_nose(p, 520, 1060, 1.3)
    u = eout(min(1, max(0, (t - 0.5) / 0.5)))
    shades(p, 470, lerp(700, 860, u), 1.0)
    p.text((540, 1420), "NOSE BLINDNESS", lambda s: MON(s, "ExtraBold"), 84 * eob(min(1, t / 0.35)), INK)
    if t > 1.6: p.text((760, 830), "(cool, though)", BOD, 38, LINE2 + (int(255 * ss((t - 1.6) / 0.3)),))

def s_brain(p, t, D):
    cam(p, 1.0)
    t2 = 3 * BEAT
    big_nose(p, 260, 1260, 0.7)
    brain(p, 740, 1050, 0.75)
    g = 1.0 if t < t2 else max(0.12, 1 - (t - t2) / 1.4)
    for i in range(7):
        q = (t * 0.9 + i / 7) % 1
        x = lerp(330, 640, q); y = lerp(1200, 1080, q) - 40 * math.sin(q * 3.14)
        p.circle((x, y), 12, 0, fill=GOLD + (int(255 * g),))
    # volume slider
    p.rrect(640, 1290, 960, 1310, 10, 4, INK, WHITE)
    kx = lerp(940, 680, 0 if t < t2 else ss((t - t2) / 1.4))
    p.rrect(640, 1290, kx, 1310, 10, 0, None, GOLD)
    p.circle((kx, 1300), 24, 5, INK, fill=WHITE)
    p.text((800, 1360), "NEW?" if t < t2 else "same old…", lambda s: MON(s, "Bold"), 32, INK if t < t2 else LINE2)

def s_house(p, t, D):
    cam(p, 1.0); ground(p)
    t2 = 3 * BEAT
    house(p, 290, 1460, 0.9, "YOURS")
    if t >= t2: house(p, 790, 1460, 0.9, "THEIRS", smelly=ss((t - t2) / 0.6), t=t)
    else: house(p, 790, 1460, 0.9, "THEIRS")
    if t < t2: qmark(p, 290, 980, ss((t - 0.8) / 0.3), 70)
    else:
        u = ss((t - t2 - 0.4) / 0.3)
        if u > 0: p.text((790, 880), "!!", lambda s: MON(s, "ExtraBold"), 70 * eob(u), RED_)

def s_why(p, t, D):
    cam(p, 1.2); ground(p)
    t2 = 3 * BEAT
    # counter + toaster
    p.rrect(560, 1300, 960, 1460, 6, 6, INK, (214, 190, 150))
    p.rrect(690, 1200, 850, 1300, 20, 6, INK, (220, 220, 226))
    p.rrect(720, 1170, 750, 1205, 4, 4, INK, (190, 140, 90)); p.rrect(790, 1170, 820, 1205, 4, 4, INK, (190, 140, 90) if t < t2 else (60, 44, 30))
    J = fig(p, 380, 1460, 1.0, look=1, acc=("hat",), eyes="dot" if t < t2 + 0.3 else "wide", mouth=None if t < t2 + 0.3 else "o",
            arms=((-0.35, -0.2), (0.35, 0.2)) if t < t2 + 0.3 else ((-2.4, 2.8), (2.4, -2.8)))
    if t >= t2:
        toast_smoke(p, 805, 1170, t, ss((t - t2) / 0.8))
        if t > t2 + 0.3: p.text((380, 1060), "!", lambda s: MON(s, "ExtraBold"), 90 * eob(min(1, (t - t2 - 0.3) / 0.25)), RED_)
    else:
        sparkle(p, 380, 1000, 26 * ss((t - 1.0) / 0.3), GOLD)

def s_spray(p, t, D):
    cam(p, 1.15); ground(p)
    t2 = 3 * BEAT
    n = sprayer(p, 440, t, t2)
    if n:
        sc = eob(min(1, ((t - t2) % 0.32) / 0.15))
        p.rrect(640, 960, 940, 1080, 14, 6, INK, WHITE)
        p.text((790, 1020), f"SPRAY ×{n}", lambda s: MON(s, "ExtraBold"), 46 * (0.9 + 0.1 * sc), RED_ if n >= 6 else INK)
    else:
        qmark(p, 600, 1040, ss((t - 0.8) / 0.3), 70)

def s_lift2(p, t, D):
    cam(p, 1.1)
    lift(p, t, people_eyes="wide", fan=True)
    for i in range(6):
        a = i * 1.047 + t * 0.6
        wisp(p, 540, 1220, 540 + 300 * math.cos(a), 1180 + 260 * math.sin(a), t, amp=30, w0=10, grow=ss((t - 0.2) / 0.6), phase=i)

def s_coffee(p, t, D):
    cam(p, 1.0)
    t2 = 3 * BEAT
    coffee_jar(p, 330, 1220)
    if t > 0.6:
        sparkle(p, 480, 1000, 24 * ss((t - 0.6) / 0.3), GOLD)
    if t >= t2:
        xmark(p, 330, 1150, (t - t2) / 0.5)
        u = ss((t - t2 - 0.6) / 0.4)
        if u > 0:
            for i in range(3):
                q = (t * 0.6 + i / 3) % 1
                p.line(p.bez((620, 1060 + i * 60), (720, 1000 + i * 60 - 40 * math.sin(q * 6)), (820, 1120 + i * 60), (920, 1060 + i * 60)), 6, (150, 186, 200, int(255 * u)))
            p.text((770, 1330), "air", BOD, 70, INK + (int(255 * u),))
            tick(p, 770, 1430, (t - t2 - 0.9) / 0.4, 50)

def s_fix(p, t, D):
    cam(p, 1.15); ground(p)
    t2 = 3 * BEAT
    p.rrect(760, 1100, 920, 1460, 6, 6, INK, (180, 140, 100)); p.dot((785, 1290), 8)
    if t < t2:
        x = lerp(380, 680, ss(t / 1.4))
        fig(p, x, 1460, 1.0, look=1, acc=("bun",), eyes="dot", mouth="smile", **(walk(t) if t < 1.4 else {}))
        for i in range(2): wisp(p, 840 - i * 60, 1060, 820 - i * 60, 900, t, amp=16, w0=7, col=(150, 186, 200), grow=1, phase=i)
    else:
        tt = t - t2
        clock(p, 840, 960, t * 3)
        J = sniff_fig(p, 420, t, sniff=tt > 0.6, eyes="bliss" if tt > 1.0 else "dot", mouth="smile" if tt > 1.0 else None)
        if tt > 1.0:
            for i in range(4): sparkle(p, 300 + i * 80, 1020 - 30 * (i % 2), 18 * ss((tt - 1.0 - i * 0.1) / 0.3), GOLD)
            p.text((560, 980), "oh hi.", BOD, 56 * eob(min(1, (tt - 1.0) / 0.3)), GOLDT)

def s_gone(p, t, D):
    cam(p, 1.2); ground(p)
    J = sniff_fig(p, 470, t, sniff=True, eyes="dot")
    qmark(p, 600, 1040, ss((t - 0.4) / 0.3), 64)
    for i in range(6):
        a = i * 1.047 + t * 0.4
        wisp(p, 470, 1260, 470 + 360 * math.cos(a), 1220 + 280 * math.sin(a), t, amp=34, w0=9, grow=ss((t - 0.2 - i * 0.08) / 0.8), phase=i)
    u = ss((t - 1.4) / 0.3)
    if u > 0:
        p.text((760, 1500), "still there", BOD, 52, GOLDT + (int(255 * u),))
        p.line([(700, 1470), (620, 1400)], 4, GOLDT + (int(255 * u),))

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    d.text((W / 2, 760), "PERFUME FACTS", font=MON(80, "ExtraBold"), fill=INK + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.3) / 0.35)
    d.text((W / 2, 860), "Next: why the same perfume smells different on you", font=BOD(42), fill=LINE2 + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.7) / 0.35)
    d.line([(W / 2 - 70, 940), (W / 2 + 70, 940)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1010), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")

PL = [
    ("hook", 5, [(0, "You spent good money on that perfume."), (2.5, "By lunch, you can’t smell it. *Gone?*")]),
    ("delete", 3, [(0, "Not gone. Your brain *deleted* it.")]),
    ("lift", 5, [(0, "And everyone around you can *still smell it.*")]),
    ("title", 4, [(0, "It’s called *nose blindness.*")]),
    ("brain", 6, [(0, "Your nose is built to notice what’s *new.*"), (3, "After a few breaths, it starts *tuning out* a smell that isn’t changing.")]),
    ("house", 6, [(0, "It’s why you can’t smell *your own house*…"), (3, "…but you notice *everyone else’s.*")]),
    ("spray", 6, [(0, "Now here’s the expensive mistake."), (3, "You can’t smell it, so you spray *again.* And again.")]),
    ("lift2", 4, [(0, "Your nose can’t tell. *Everyone else can.*")]),
    ("send", 4, [(0, "Send this to the friend who sprays *ten times.*")]),
    ("coffee", 6, [(0, "And those coffee beans at perfume counters?"), (3, "In one study, they didn’t help. *Plain air* did better.")]),
    ("fix", 6, [(0, "The fix? Step away for a *few minutes.*"), (3, "Then smell again.")]),
    ("notice", 5, [(0, "So when you think it’s faded…"), (2.5, "…the people near you are still *noticing.*")]),
    ("promo", 6, [(0, "So pick one you’d love to be *remembered* by."), (3, "Find yours with the *quiz.*")]),
    ("aend", 5, []),
]
L.setup(PL)
L.CARDS["aend"] = c_end
L.SCENES.update(delete=s_delete, notice=s_notice, hook=s_hook2, lift=s_lift, title=s_title, brain=s_brain, house=s_house, why=s_why, spray=s_spray, lift2=s_lift2,
                coffee=s_coffee, fix=s_fix, gone=s_gone,
                send=lambda p, t, D: PC.send_scene(p, t, D, "the 10-spray friend"))
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False
L.POST_SCENE = sketch.post
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        names = sys.argv[2:] or None
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.3, 0.85) if not names or n in names]
        L.stills(ts, "nb")
    else:
        L.run(L.OUT + "perfume_facts_ep2_v2_silent.mp4")
