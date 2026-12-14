# Shared drawing helpers for Perfume Facts Ep 4-6
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
import numpy as np
from PIL import ImageDraw
import story_lib as L
from story_lib import *
from build_riya import eout, cam
from build_all import poof, walk
from story_extra import waves
import pf_common as PC

COPPER = (184, 115, 51); CLAY = (176, 120, 80); EARTH = (150, 110, 74); RAIN = (120, 150, 200); SKY = (214, 230, 232)
F = lambda st: (lambda s: MON(s, st))

def rain(p, x0, x1, y0, y1, t, n=26, a=1.0, speed=1.6, seed=2):
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(x0, x1); ph = rng.random()
        q = (t * speed + ph) % 1; y = y0 + (y1 - y0) * q
        p.line([(x, y), (x - 6, y + 34)], 4, RAIN + (int(220 * a),))

def cloud(p, x, y, s=1.0, col=(210, 210, 214)):
    for dx, r in ((-80, 60), (0, 85), (85, 58), (40, 40), (-40, 45)):
        p.circle((x + dx * s, y + (10 if r < 50 else 0) * s), r * s, 6, INK, fill=col)

def cracked(p, y=1460, x0=80, x1=1000, wet=0.0):
    col = tuple(int(lerp(a, b, wet)) for a, b in zip((214, 176, 130), (120, 86, 60)))
    p.rrect(x0, y, x1, y + 120, 6, 5, INK, col)
    rng = random.Random(5)
    for i in range(9):
        x = rng.uniform(x0 + 40, x1 - 40)
        p.line([(x, y + 6), (x + rng.uniform(-30, 30), y + 50), (x + rng.uniform(-40, 40), y + 110)], 3, INK + (int(200 * (1 - wet)),))

def label_bottle(p, cx, by, h, txt, cap=GOLD, fill=WHITE):
    top = bottle(p, cx, by, h, label=False, cap_col=cap, fill=fill)
    bh = 0.6 * h; lw = 0.42 * h
    p.rrect(cx - lw / 2, by - bh * 0.74, cx + lw / 2, by - bh * 0.26, 0.03 * h, 4, GOLDT, (250, 244, 230))
    p.text((cx, by - bh * 0.5), txt, F("ExtraBold"), 0.13 * h, INK)
    return top

def bacteria(p, x, y, t, n=7, s=1.0):
    rng = random.Random(9)
    for i in range(n):
        bx = x + rng.uniform(-150, 150) * s + 10 * math.sin(t * 2 + i); by = y + rng.uniform(-90, 90) * s + 8 * math.cos(t * 2.3 + i)
        a = rng.uniform(0, 3.14)
        dx, dy = 34 * s * math.cos(a), 34 * s * math.sin(a)
        p.line([(bx - dx, by - dy), (bx + dx, by + dy)], 26 * s, (150, 190, 120))
        p.line([(bx - dx, by - dy), (bx + dx, by + dy)], 4, INK + (120,))
        p.dot((bx + dx * 0.3, by + dy * 0.3), 4 * s); p.dot((bx - dx * 0.3, by - dy * 0.3), 4 * s)

def pool(p, t, u=1.0):
    p.poly([(160, 1180), (920, 1180), (1000, 1460), (80, 1460)], fill=(170, 210, 226), col=INK, w=7)
    for i in range(4):
        y = 1230 + i * 55; p.line([(140 + i * 18 + 30 * math.sin(t + i), y), (940 - i * 18, y + 6)], 3, WHITE + (160,))
    if u > 0:
        g = 0.6 + 0.4 * math.sin(t * 5)
        p.circle((560, 1330), 34 * g + 6, 0, fill=GOLD + (90,)); p.dot((560, 1330), 9, GOLD)

def calendar(p, x, y, txt, s=1.0, top=RED):
    p.rrect(x - 110 * s, y - 100 * s, x + 110 * s, y + 100 * s, 14, 6, INK, WHITE)
    p.rrect(x - 110 * s, y - 100 * s, x + 110 * s, y - 50 * s, 14, 0, None, top)
    p.text((x, y + 25 * s), txt, F("ExtraBold"), 52 * s, INK)

def fire(p, x, y, t, s=1.0):
    for i in range(5):
        h = (60 + 25 * math.sin(t * 9 + i * 1.7)) * s; dx = (i - 2) * 22 * s
        p.poly([(x + dx - 18 * s, y), (x + dx + 18 * s, y), (x + dx + 4 * s, y - h)], fill=(240, 150, 60, 230), w=0)
        p.poly([(x + dx - 9 * s, y), (x + dx + 9 * s, y), (x + dx + 2 * s, y - h * 0.55)], fill=(250, 210, 90, 240), w=0)
    for k in range(3): p.line([(x - 60 * s, y + 8 + k * 8), (x + 60 * s, y + 4 + k * 8)], 9 * s, (110, 70, 40))

def deg(p, x, y, t, s=1.0):
    fire(p, x, y + 120 * s, t, s)
    p.circle((x, y), 110 * s, 7, INK, fill=COPPER)
    p.rrect(x - 60 * s, y - 130 * s, x + 60 * s, y - 95 * s, 10, 6, INK, COPPER)
    p.line([(x - 70 * s, y - 40 * s), (x + 70 * s, y - 50 * s)], 4, (230, 170, 110))

def receiver(p, x, y, t, s=1.0):
    p.rrect(x - 150 * s, y - 10 * s, x + 150 * s, y + 140 * s, 12, 6, INK, (170, 210, 226))
    waves(p, y + 20 * s, t, x - 140 * s, x + 140 * s)
    p.circle((x, y - 10 * s), 80 * s, 7, INK, fill=COPPER)

def scarf(p, x, y, t, s=1.0, col=(200, 90, 90)):
    pts = [(x + (i * 18 - 120) * s, y + 30 * math.sin(i * 0.5 + t * 2) * s) for i in range(15)]
    p.line(pts, 46 * s, col); p.line(pts, 3, INK + (90,))
    for k in range(4): p.line([(x + (110 + k * 8) * s, y + 10 * s), (x + (114 + k * 8) * s, y + 70 * s)], 4, col)

def weave(p, cx, cy, t, trap=1.0):
    for i in range(9):
        y = cy - 240 + i * 60; p.line([(cx - 300, y + 10 * math.sin(i)), (cx + 300, y - 10 * math.sin(i))], 18, (226, 214, 196))
        x = cx - 240 + i * 60; p.line([(x, cy - 300), (x + 8, cy + 300)], 18, (206, 190, 166))
    p.rrect(cx - 310, cy - 310, cx + 310, cy + 310, 20, 6, INK, None)
    rng = random.Random(3)
    for i in range(16):
        x0, y0 = cx + rng.uniform(-260, 260), cy + rng.uniform(-260, 260)
        j = 6 * math.sin(t * 3 + i) * (1 - trap * 0.7)
        p.dot((x0 + j, y0), 9, GOLD)

def kidify(p, x, t, u):
    s = lerp(1.0, 0.62, u)
    return fig(p, x, 1460, s, look=1, acc=("bun",) if u < 0.5 else ("pony",), eyes="bliss", mouth="smile")

def brain2(p, x, y, s=1.0, lit=(0, 0)):
    pts = []
    for i in range(40):
        a = i / 40 * 6.283; r = (150 + 14 * math.sin(a * 9)) * s
        pts.append((x + r * 1.25 * math.cos(a), y + r * 0.9 * math.sin(a)))
    p.poly(pts, fill=(236, 200, 196), col=INK, w=6)
    for k in range(4):
        cx = x + (-110 + k * 70) * s
        p.line(p.bez((cx, y - 60 * s), (cx + 30 * s, y - 20 * s), (cx - 30 * s, y + 20 * s), (cx + 10 * s, y + 60 * s)), 3)
    if lit[0] > 0:
        p.circle((x - 40 * s, y + 50 * s), 34 * s, 5, INK, fill=(230, 120, 120, int(255 * lit[0])))
    if lit[1] > 0:
        p.poly([(x + (10 + 60 * math.cos(a)) * s, y + (50 + 22 * math.sin(a)) * s) for a in np.linspace(0, 6.283, 20)], fill=(250, 200, 90, int(255 * lit[1])), col=INK, w=5)

def end_card(next_line):
    def c(img, t):
        d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
        d.text((W / 2, 760), "PERFUME FACTS", font=MON(80, "ExtraBold"), fill=INK + (int(255 * u),), anchor="mm")
        u2 = ss((t - 0.3) / 0.35)
        d.text((W / 2, 860), next_line, font=BOD(42), fill=LINE2 + (int(255 * u2),), anchor="mm")
        u3 = ss((t - 0.7) / 0.35)
        d.line([(W / 2 - 70, 940), (W / 2 + 70, 940)], fill=GOLD + (int(255 * u3),), width=3)
        d.text((W / 2, 1010), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")
    return c

def finish(PL, scenes, endline, out, tag):
    L.setup(PL)
    L.CARDS["aend"] = end_card(endline)
    L.SCENES.update(scenes)
    L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
    L.PROMO_WISPS = False
    import sketch; L.POST_SCENE = sketch.post
    L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts/"
    if __import__("__main__").__name__ and len(sys.argv) > 1 and sys.argv[0].endswith(out):
        pass

def main(PL, tag, out):
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        names = sys.argv[2:] or None
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.3, 0.85) if not names or n in names]
        L.stills(ts, tag)
    else:
        L.run(L.OUT + out)
