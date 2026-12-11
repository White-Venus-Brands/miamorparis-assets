# Wish Granted, Ep.1 sample: Riya can digest anything (hand-drawn stick figures), 11 Dec 2026
import sys, math, random, os
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
import sketch

def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def spring(t, f=14, d=5): return 0 if t <= 0 else 1 - math.exp(-d * t) * math.cos(f * t)
OLIVE = (74, 84, 56)

def table(p):
    p.line([(250, 1300), (830, 1300)], 9); p.line([(290, 1300), (290, 1460)], 7); p.line([(790, 1300), (790, 1460)], 7)

def riya(p, x, t, hand=None, mouth=None, eyes="dot", lean=0.0, look=1, frizz=0.0, arms=None, legs=(0.16, -0.16), sweat=0.0):
    if arms is None:
        if hand is not None:
            arms = ((-0.3, -0.2), (hand[0], hand[1]))
        else:
            arms = ((-0.3, -0.2), (0.3, 0.2))
    J = fig(p, x, 1460, 1.05, look=look, acc=("pony",), dress=WHITE, eyes=eyes, mouth=mouth, lean=lean, arms=arms, legs=legs)
    hc, R = J["hc"], J["R"]
    if frizz > 0:
        for i in range(14):
            a = math.pi * (1.05 + 0.9 * i / 13); r0 = R + 4; r1 = R + 18 + 22 * frizz * (0.6 + 0.4 * ((i * 7) % 3) / 2)
            p.line([(hc[0] + r0 * math.cos(a), hc[1] + r0 * math.sin(a)), (hc[0] + (r0 + r1) / 2 * math.cos(a + 0.08), hc[1] + (r0 + r1) / 2 * math.sin(a + 0.08)), (hc[0] + r1 * math.cos(a), hc[1] + r1 * math.sin(a))], 4)
    if sweat > 0:
        for i in range(2):
            ph = (t * 1.4 + i * 0.5) % 1
            p.dot((hc[0] - R - 10 - i * 14, hc[1] - 10 + ph * 50), 7 * sweat, (120, 160, 200, int(255 * (1 - ph))))
    return J

def mouth_pt(J, look=1): hc, R = J["hc"], J["R"]; return (hc[0] + look * R * 0.55, hc[1] + R * 0.35)

def bites(p, cx, cy, r, n, rad):
    for i in range(n):
        a = -0.6 + i * 0.55; p.circle((cx + r * math.cos(a), cy + r * math.sin(a)), rad, 0, fill=PAPER)

def pizza(p, x, y, s, nb):
    pts = [(x - 40 * s, y - 60 * s), (x + 40 * s, y - 60 * s), (x, y + 70 * s)]
    p.poly(pts, fill=(236, 196, 120), col=INK, w=5); p.line([(x - 46 * s, y - 64 * s), (x + 46 * s, y - 64 * s)], 12 * s, (200, 150, 80))
    for (dx, dy) in ((-14, -30), (14, -20), (0, 10)): p.dot((x + dx * s, y + dy * s), 9 * s, RED)
    for i in range(nb): p.circle((x - 30 * s + i * 30 * s, y - 70 * s), 22 * s, 0, fill=PAPER)

def box(p, x, y, s, nb):
    p.rrect(x - 70 * s, y - 70 * s, x + 70 * s, y + 50 * s, 6, 5, INK, (226, 200, 160)); p.line([(x - 70 * s, y - 40 * s), (x + 70 * s, y - 40 * s)], 4)
    p.text((x, y + 5 * s), "PIZZA", lambda q: MON(q, "Bold"), 30 * s, RED)
    for i in range(nb): p.circle((x + 60 * s, y - 60 * s + i * 40 * s), 30 * s, 0, fill=PAPER)

def plate(p, x, y, s, nb):
    p.circle((x, y), 70 * s, 6, INK, fill=WHITE); p.circle((x, y), 48 * s, 3, LINE2 + (160,))
    for i in range(nb): p.circle((x + 62 * s * math.cos(-0.5 + i * 0.7), y + 62 * s * math.sin(-0.5 + i * 0.7)), 30 * s, 0, fill=PAPER)

def grenade(p, x, y, s=1.0, pin=True):
    p.rrect(x - 34 * s, y - 40 * s, x + 34 * s, y + 46 * s, 30 * s, 6, INK, OLIVE)
    for i in range(3): p.line([(x - 30 * s, y - 14 * s + i * 22 * s), (x + 30 * s, y - 14 * s + i * 22 * s)], 3, INK)
    p.rrect(x - 14 * s, y - 62 * s, x + 14 * s, y - 38 * s, 4, 5, INK, (150, 150, 140))
    p.line([(x + 12 * s, y - 56 * s), (x + 44 * s, y - 30 * s), (x + 44 * s, y + 10 * s)], 6, INK)
    if pin: p.circle((x - 26 * s, y - 56 * s), 14 * s, 5, GOLD)

def crumbs(p, x, y, t0, t, n=10):
    if t < t0: return
    q = t - t0; rng = random.Random(int(t0 * 100))
    for i in range(n):
        vx = rng.uniform(-90, 90); vy = rng.uniform(-120, -20); a = max(0, 1 - q / 0.8)
        if a > 0: p.dot((x + vx * q, y + vy * q + 700 * q * q), 5, LINE2 + (int(220 * a),))

def eat_item(p, t, D, draw_item, chew_times, tag_t=None):
    # item rises from the table to the mouth, loses a bite at each chew time
    J0 = riya(p, 460, t, hand=(1.1, -1.4) if t > 0.3 else None, mouth="o" if any(0 < t - c < 0.18 for c in chew_times) else "smile")
    m = mouth_pt(J0)
    nb = sum(1 for c in chew_times if t > c)
    if nb < len(chew_times) + 0:
        u = eout((t - 0.05) / 0.4); x = lerp(640, m[0] + 60, u); y = lerp(1250, m[1] + 30, u)
        if nb < len(chew_times): draw_item(p, x, y, 0.8, nb)
    for c in chew_times: crumbs(p, m[0] + 40, m[1] + 20, c, t)

# ---------------- scenes ----------------
def cam(p, k): p.cx, p.cy = 520, 1380; p.k = k

def s_eat(p, t, D):
    cam(p, 1.38 + 0.05 * t / D)
    ground(p); table(p)
    eat_item(p, t, D, pizza, [1.2, 1.8, 2.3])

def s_anything(p, t, D):
    cam(p, 1.43)
    ground(p); table(p)
    items = [(box, 0.0), (plate, 1.33), (None, 2.66)]
    seg = 0 if t < 1.33 else (1 if t < 2.66 else 2)
    st = items[seg][1]; lt = t - st
    if seg < 2:
        eat_item(p, lt, 1.33, items[seg][0], [0.55, 0.85, 1.1])
    else:
        # the table itself: she leans down and chomps a corner, table tilts
        tilt = min(1, max(0, (lt - 0.6) / 0.3))
        if lt > 0.55:
            for (bx, r) in ((560, 26), (594, 20), (622, 16)): p.circle((bx, 1300), r, 0, fill=PAPER)
        J = riya(p, 460, lt, lean=0.42 * eout(lt / 0.4) * (1 - eout((lt - 0.9) / 0.4)), mouth="o" if 0.4 < lt < 0.7 else "smile")
        crumbs(p, 580, 1300, 0.55, lt, 16)


def s_grenade(p, t, D):
    cam(p, 1.43 + 0.12 * ss(t / D))
    ground(p); table(p)
    g = 1.25
    J = riya(p, 460, t, hand=(1.1, -1.4) if t < g + 0.1 else None, mouth="o" if g - 0.1 < t < g + 0.15 else ("smile" if t > 2.6 else None), eyes="wide" if g < t < 2.4 else "dot")
    m = mouth_pt(J)
    if t < g:
        u = eout(t / 0.6); grenade(p, lerp(650, m[0] + 50, u), lerp(1220, m[1] + 30, u), 0.8)
    if t > g + 0.2 and t < 2.3:
        q = (t - g - 0.2) / 1.0; nx = J["neck"][0]; ny = lerp(J["neck"][1] - 10, J["hip"][1] - 20, q)
        p.circle((nx, ny), 16, 4, INK, fill=OLIVE)
    if 1.9 < t < 2.4:
        hip = J["hip"]; a = 0.5 + 0.5 * math.sin(t * 40); p.dot((hip[0], hip[1] - 40), 10 + 6 * a, RED + (int(160 * a),))
    if t > 2.4:
        q = (t - 2.4) / 0.9
        for i in range(3):
            r = 16 + 40 * q + i * 14; p.circle((m[0] + 40 + 60 * q, m[1] - 40 - 80 * q - i * 20), r, 4, LINE2 + (int(200 * max(0, 1 - q)),))
        if q < 1: p.text((m[0] + 150, m[1] - 120 - 40 * q), "*burp*", BOD, 44, INK + (int(255 * min(1, (1 - q) * 3)),))


def door(p, x, rattle=0.0, open_=0.0, t=0):
    ox = rattle * math.sin(t * 70) * 6
    p.rrect(x - 130, 920, x + 130, 1460, 6, 7, INK, (236, 226, 206))
    if open_ > 0:
        p.poly([(x - 120, 930), (x - 120 + 240 * (1 - open_), 910), (x - 120 + 240 * (1 - open_), 1475), (x - 120, 1460)], fill=(220, 206, 180), col=INK, w=6)
    else:
        p.rrect(x - 120 + ox, 930, x + 120 + ox, 1460, 4, 6, INK, (220, 206, 180))
        p.dot((x + 90 + ox, 1200), 9); p.rrect(x - 50 + ox, 980, x + 50 + ox, 1040, 6, 4, INK, WHITE)
        p.text((x + ox, 1010), "WC", lambda q: MON(q, "Bold"), 34, INK)

def bombsquad(p, x, t, faint=0.0):
    sit = faint > 0.5
    J = fig(p, x, 1460, 1.05, look=-1, eyes="wide", arms=((-0.6, -1.0), (0.4, 0.3)) if not sit else ((-1.2, -0.6), (1.2, 0.6)),
            legs=(0.2, -0.2) if not sit else (1.4, -1.4))
    hc, R = J["hc"], J["R"]
    p.circle(hc, R + 10, 6, INK, fill=(140, 150, 120)); p.rrect(hc[0] - R - 6, hc[1] - 8, hc[0] - 2, hc[1] + 16, 4, 4, INK, (190, 214, 220))
    nk, hp = J["neck"], J["hip"]
    p.rrect(min(nk[0], hp[0]) - 34, nk[1] + 6, max(nk[0], hp[0]) + 34, hp[1] + 10, 14, 6, INK, (140, 150, 120))
    if not sit:
        h = J["hands"][0]; p.circle(h, 16, 4, INK, fill=WHITE); p.line([h, (h[0] + 8 * math.cos(t * 6), h[1] + 8 * math.sin(t * 6))], 3)
    else:
        for i in range(4):
            a = t * 5 + i * 1.57; sparkle(p, hc[0] + 70 * math.cos(a), hc[1] - 50 + 18 * math.sin(a), 12, GOLD, 255, 3)
    return J

def s_bathroom(p, t, D):
    p.cx, p.cy = 560, 1300; p.k = 1.2 + 0.03 * t / D
    ground(p)
    for y in range(880, 1460, 70): p.line([(60, y), (1020, y)], 2, LINE2 + (60,))
    door(p, 430, t=t)
    walk = eout(t / 1.6)
    if t < 1.9:
        ph = t * 9 * (1 - walk)
        riya(p, lerp(820, 470, walk), t, look=-1, sweat=1.0, eyes="wide", legs=(0.3 * math.sin(ph), -0.3 * math.sin(ph)))
    else:
        door(p, 430, t=t)
    if t > 2.0:
        u = eout((t - 2.0) / 1.0); bombsquad(p, lerp(1150, 800, u), t)

def s_boom(p, t, D):
    p.cx, p.cy = 560, 1300; p.k = 1.2
    tb = 2.0
    shake = math.exp(-6 * max(0, t - tb)) if t > tb else 0
    p.ox = 10 * shake * math.sin(t * 90); p.oy = 8 * shake * math.cos(t * 70)
    ground(p)
    for y in range(880, 1460, 70): p.line([(60, y), (1020, y)], 2, LINE2 + (60,))
    rattle = min(1, t / 1.8) if t < tb else 0
    op = eout((t - 3.0) / 0.4)
    door(p, 430, rattle=rattle, open_=op, t=t)
    if t < tb:
        n = 3 - int(t / 0.6)
        if n > 0: p.text((430, 840), str(n), lambda q: MON(q, "ExtraBold"), 110 * (1 + 0.2 * (1 - (t % 0.6) / 0.6)), RED)
    if t > tb:
        q = (t - tb) / 1.4; rng = random.Random(5)
        for i in range(16):
            sx, sy = rng.choice([(310, rng.uniform(940, 1440)), (550, rng.uniform(940, 1440)), (rng.uniform(310, 550), 1450)])
            d = 60 + 160 * eout(q); ang = rng.uniform(0, 6.28)
            p.circle((sx + d * math.cos(ang) * 0.6, sy + d * math.sin(ang) * 0.4 - 80 * q), 30 + 20 * q, 0, fill=(200, 194, 184, int(230 * max(0, 1 - q))))
        if q < 1: p.text((430, 820), "BOOM", lambda s: MON(s, "ExtraBold"), 140 * eob(min(1, q * 3)), RED + (int(255 * max(0, 1 - q * 0.8)),))
    bombsquad(p, 800, t, faint=eout((t - tb - 0.1) / 0.5))
    if t > 3.0:
        u = eout((t - 3.2) / 0.8)
        J = riya(p, lerp(430, 560, u), t, look=1, frizz=1.0, mouth="smile", eyes="dot", arms=((-0.3, -0.2), (2.3, 2.9)))

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    d.text((W / 2, 780), "WISH GRANTED", font=MON(84, "ExtraBold"), fill=GOLDT + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.3) / 0.35)
    d.text((W / 2, 870), "Episode 1: Riya", font=BOD(60), fill=INK + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.8) / 0.35)
    d.text((W / 2, 1010), "Next: the guy who teleports", font=BOD(50), fill=LINE2 + (int(255 * u3),), anchor="mm")
    d.text((W / 2, 1070), "into his nani’s kitchen.", font=BOD(50), fill=LINE2 + (int(255 * u3),), anchor="mm")
    d.line([(W / 2 - 70, 1150), (W / 2 + 70, 1150)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1215), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")

PL = [
    ("eat", 4, [(0, "Riya wished she could *eat anything.*")]),
    ("anything", 6, [(0, "Wish granted. Pizza. The box. The plate."), (4, "The *table.*")]),
    ("grenade", 5, [(0, "Even a *grenade.*")]),
    ("bathroom", 6, [(0, "Eating it is easy…"), (2.5, "…the hard part is the *bathroom.*")]),
    ("boom", 7, [(0, "Every morning is a *bomb disposal mission.*")]),
    ("wend", 5, []),
]
L.setup(PL)
L.CARDS["wend"] = c_end
L.SCENES.update(eat=s_eat, anything=s_anything, grenade=s_grenade, bathroom=s_bathroom, boom=s_boom)
L.POST_SCENE = sketch.post
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.3, 0.75)]
        L.stills(ts, "wr")
    else:
        L.run(L.OUT + "riya_sample_silent.mp4")
