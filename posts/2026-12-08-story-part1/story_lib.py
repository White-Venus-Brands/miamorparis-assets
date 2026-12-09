# "The banned perfume" Part 1: stick-figure story reel (Mi Amor Paris AI page), 8 Dec 2026
import math, os, sys, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/home/claude/miamorparis-assets/"
OUT = R + "posts/2026-12-08-story-part1/"
W, H, SS, FPS = 1080, 1920, 2, 25
BEAT = 60 / 90
PAPER = (244, 238, 226); INK = (28, 24, 20); GOLD = (196, 154, 78); GOLDT = (160, 118, 46)
RED = (128, 20, 28); WHITE = (252, 249, 242); LINE2 = (70, 62, 54)

# ---------------- timeline: (scene, beats, [(beat_offset, text)]) ----------------
PL = [
    ("paris", 4, [(0, "In 1926, Paris *banned* a perfume.")]),
    ("paris2", 3, [(0, "Not because it smelled bad.")]),
    ("street", 5, [(0, "Because no one could *forget* the person wearing it.")]),
    ("atelier", 5, [(0, "Élise, a young perfumer, made it for one man."), (3, "*Henri.*")]),
    ("engaged", 3, [(0, "But Henri was marrying *someone else.*")]),
    ("night", 6, [(0, "The night before the wedding, she gave him the bottle."), (3.5, "*“Wear it tomorrow.”*")]),
    ("wedding", 5, [(0, "At the wedding, the bride leaned in close…"), (3, "…and *froze.*")]),
    ("guests", 4, [(0, "Then *every guest* turned to look at him.")]),
    ("shop", 6, [(0, "A week later, police sealed Élise’s shop."), (3.5, "The formula *vanished.*")]),
    ("delhi", 3, [(0, "100 years later. *Delhi.*")]),
    ("almirah", 6, [(0, "Riya finds an old bottle in her nani’s almirah."), (3.5, "The label says: *É*")]),
    ("spray", 3, [(0, "She sprays it *once.*")]),
    ("buzz", 3, [(0, "Her phone buzzes. *Unknown number:*")]),
    ("phone", 4, []),
    ("part2", 3, []),
    ("promo", 4, [(0, "You don’t need a lost formula to be *remembered.*")]),
    ("end", 5, []),
]
def setup(pl):
    global PL, STARTS, TOTAL, NF, LAYOUTS
    PL = pl; STARTS = []; acc = 0
    for p in PL: STARTS.append(acc); acc += p[1]
    TOTAL = acc * BEAT; NF = int(round(TOTAL * FPS)); LAYOUTS = [layout(p[2]) if p[2] else [] for p in PL]

# ---------------- fonts ----------------
_F = {}
def BOD(s, w=500, opsz=28):
    k = ("b", s, w, opsz)
    if k not in _F:
        f = ImageFont.truetype(R + "assets/fonts/BodoniModa-Italic[opsz,wght].ttf", int(s)); f.set_variation_by_axes([w, opsz]); _F[k] = f
    return _F[k]
def BODR(s, w=500):
    k = ("br", s, w)
    if k not in _F:
        f = ImageFont.truetype(R + "assets/fonts/BodoniModa[opsz,wght].ttf", int(s)); f.set_variation_by_axes([w, 28]); _F[k] = f
    return _F[k]
def MON(s, st="Medium"):
    k = ("m", s, st)
    if k not in _F:
        f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", int(s)); f.set_variation_by_name(st); _F[k] = f
    return _F[k]

def ss(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def eob(x):  # ease out back
    x = min(1, max(0, x)); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- pen with camera ----------------
class Pen:
    def __init__(s, img):
        s.im = img; s.d = ImageDraw.Draw(img, "RGBA"); s.k = 1.0; s.cx = 540; s.cy = 1150; s.ox = 0; s.oy = 0
    def P(s, x, y): return ((s.cx + (x - s.cx) * s.k + s.ox) * SS, (s.cy + (y - s.cy) * s.k + s.oy) * SS)
    def wd(s, w): return max(1, int(round(w * s.k * SS)))
    def line(s, pts, w=7, col=INK):
        q = [s.P(*p) for p in pts]; ww = s.wd(w)
        if len(q) > 1: s.d.line(q, fill=col, width=ww, joint="curve")
        r = ww / 2
        for p in (q[0], q[-1]): s.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)
    def circle(s, c, r, w=7, col=INK, fill=None):
        x, y = s.P(*c); rr = r * s.k * SS
        s.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=fill, outline=col if w else None, width=s.wd(w) if w else 0)
    def dot(s, c, r, col=INK): s.circle(c, r, 0, fill=col)
    def poly(s, pts, fill=None, col=INK, w=7):
        q = [s.P(*p) for p in pts]
        if fill is not None: s.d.polygon(q, fill=fill)
        if w: s.line(list(pts) + [pts[0]], w, col)
    def rrect(s, x0, y0, x1, y1, r, w=7, col=INK, fill=None):
        a = s.P(x0, y0); b = s.P(x1, y1)
        s.d.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=r * s.k * SS, fill=fill, outline=col if w else None, width=s.wd(w) if w else 0)
    def bez(s, p0, p1, p2, p3=None, n=36):
        pts = []
        for i in range(n + 1):
            u = i / n
            if p3 is None:
                x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0]; y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]
            else:
                x = (1-u)**3*p0[0] + 3*(1-u)**2*u*p1[0] + 3*(1-u)*u*u*p2[0] + u**3*p3[0]
                y = (1-u)**3*p0[1] + 3*(1-u)**2*u*p1[1] + 3*(1-u)*u*u*p2[1] + u**3*p3[1]
            pts.append((x, y))
        return pts
    def text(s, c, txt, font_fn, size, col=INK, anchor="mm"):
        f = font_fn(max(6, size * s.k * SS)); s.d.text(s.P(*c), txt, font=f, fill=col, anchor=anchor)

# ---------------- primitives ----------------
def wisp(p, x0, y0, x1, y1, t, amp=26, freq=1.6, w0=9, grow=1.0, col=GOLD, alpha=1.0, n=46, phase=0):
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    pts = []
    m = max(2, int(n * grow))
    for i in range(m + 1):
        u = i / n
        off = amp * math.sin(2 * math.pi * (u * freq - t * 0.55) + phase) * (0.25 + u)
        pts.append((x0 + dx * u + nx * off, y0 + dy * u + ny * off, u))
    for i in range(len(pts) - 1):
        u = pts[i][2]; a = int(255 * alpha * (1 - u) ** 0.8 * min(1, u * 8 + 0.15))
        if a <= 2: continue
        p.line([pts[i][:2], pts[i + 1][:2]], max(1.2, w0 * (1 - u) + 1.5), col + (a,))

def sparkle(p, x, y, r, col=GOLD, a=255, w=4):
    p.line([(x - r, y), (x + r, y)], w, col + (a,)); p.line([(x, y - r), (x, y + r)], w, col + (a,))
    r2 = r * 0.45; p.line([(x - r2, y - r2), (x + r2, y + r2)], w * 0.6, col + (a,)); p.line([(x - r2, y + r2), (x + r2, y - r2)], w * 0.6, col + (a,))

def heart(p, x, y, r, col=GOLD, w=5, crack=0.0):
    L = p.bez((x, y + r), (x - r * 1.9, y - r * 0.2), (x - r * 0.8, y - r * 1.6), (x, y - r * 0.55))
    Rr = p.bez((x, y - r * 0.55), (x + r * 0.8, y - r * 1.6), (x + r * 1.9, y - r * 0.2), (x, y + r))
    p.line(L + Rr[1:], w, col)
    if crack > 0:
        pts = [(x, y - r * 0.55), (x - r * 0.2, y - r * 0.1), (x + r * 0.15, y + r * 0.25), (x - r * 0.05, y + r * 0.7)]
        n = int(1 + crack * 3); p.line(pts[:n + 1], w * 0.8, INK)

def bottle(p, cx, by, h, label=True, cap_col=INK, fill=WHITE, w=6, tilt=0):
    bw = 0.62 * h; bh = 0.6 * h
    p.rrect(cx - bw / 2, by - bh, cx + bw / 2, by, 0.12 * h, w, INK, fill)
    nw = 0.2 * h; p.rrect(cx - nw / 2, by - bh - 0.08 * h, cx + nw / 2, by - bh + 2, 2, w * 0.8, INK, fill)
    cw = 0.3 * h; p.rrect(cx - cw / 2, by - bh - 0.3 * h, cx + cw / 2, by - bh - 0.07 * h, 0.04 * h, 0, None, cap_col)
    if label:
        lw = 0.36 * h; p.rrect(cx - lw / 2, by - bh * 0.72, cx + lw / 2, by - bh * 0.28, 0.02 * h, w * 0.5, GOLDT, None)
        p.text((cx, by - bh * 0.5), "É", BODR, 0.2 * h, INK)
    return (cx, by - bh - 0.3 * h)  # top of cap

def ground(p, y=1460, x0=80, x1=1000): p.line([(x0, y), (x1, y)], 4, LINE2 + (200,))

# ---------------- stick figure ----------------
def fig(p, x, yg, s=1.0, look=0.0, lean=0.0, legs=(0.16, -0.16), arms=((-0.35, -0.2), (0.35, 0.2)), acc=(), eyes="dot",
        w=7, dress=None, mouth=None, hold=None):
    Lg, T, Rh, UA, LA = 105 * s, 115 * s, 34 * s, 58 * s, 52 * s
    hip = (x, yg - Lg * math.cos(max(abs(legs[0]), abs(legs[1])) * 0.5))
    J = {}
    feet = [(hip[0] + Lg * math.sin(a), hip[1] + Lg * math.cos(a)) for a in legs]
    neck = (hip[0] + T * math.sin(lean), hip[1] - T * math.cos(lean))
    hc = (neck[0] + (Rh + 6 * s) * math.sin(lean), neck[1] - (Rh + 6 * s) * math.cos(lean))
    sh = (hip[0] + (neck[0] - hip[0]) * 0.86, hip[1] + (neck[1] - hip[1]) * 0.86)
    for f in feet: p.line([hip, f], w)
    if dress:
        sk = [(hip[0] + (neck[0]-hip[0]) * 0.25, hip[1] + (neck[1]-hip[1]) * 0.25), (hip[0] + 42 * s, hip[1] + 62 * s), (hip[0] - 42 * s, hip[1] + 62 * s)]
        p.poly(sk, fill=dress, col=INK, w=w * 0.85)
    p.line([hip, neck], w)
    hands = []
    for (a1, a2) in arms:
        el = (sh[0] + UA * math.sin(a1), sh[1] + UA * math.cos(a1))
        hd = (el[0] + LA * math.sin(a2), el[1] + LA * math.cos(a2))
        p.line([sh, el, hd], w); hands.append(hd)
    # accessories behind head
    sg = 1 if look >= 0 else -1
    if "veil" in acc:
        top = (hc[0], hc[1] - Rh * 0.9)
        vp = p.bez(top, (hc[0] - sg * Rh * 2.2, hc[1] - Rh * 0.2), (hc[0] - sg * Rh * 2.4, hc[1] + Rh * 2.5), (hc[0] - sg * Rh * 1.2, hc[1] + Rh * 3.4))
        p.poly(vp + [(hc[0], hc[1])], fill=(255, 255, 255, 150), col=INK + (120,), w=3)
    if "pony" in acc:
        b = (hc[0] - sg * Rh * 0.85, hc[1] - Rh * 0.45)
        p.line(p.bez(b, (b[0] - sg * Rh * 1.2, b[1] - Rh * 0.3), (b[0] - sg * Rh * 1.1, b[1] + Rh * 1.4)), 11 * s)
    if "bun" in acc:
        bp = (hc[0] - sg * Rh * 0.85, hc[1] - Rh * 0.6) if abs(look) > 0.2 else (hc[0], hc[1] - Rh * 1.1)
        p.dot(bp, Rh * 0.42)
    p.circle(hc, Rh, w, INK, fill=PAPER)
    if "bob" in acc:
        pts = [(hc[0] + (Rh + 3 * s) * math.cos(a), hc[1] + (Rh + 3 * s) * math.sin(a)) for a in np.linspace(math.pi * 0.95, math.pi * 2.05, 24)]
        p.line(pts, 12 * s)
    if "hat" in acc:
        by = hc[1] - Rh * 0.55
        dome = [(hc[0] + Rh * 0.78 * math.cos(a), by - Rh * 0.85 * math.sin(a)) for a in np.linspace(0, math.pi, 20)]
        p.poly(dome, fill=INK, col=INK, w=w * 0.6)
        p.line([(hc[0] - Rh * 1.25, by), (hc[0] + Rh * 1.25, by)], 8 * s)
    if "cap" in acc:
        by = hc[1] - Rh * 0.6
        p.poly([(hc[0] - Rh * 0.85, by), (hc[0] + Rh * 0.85, by), (hc[0] + Rh * 1.0, by - Rh * 0.6), (hc[0] - Rh * 1.0, by - Rh * 0.6)], fill=INK, col=INK, w=3)
        p.line([(hc[0], by + 2), (hc[0] + sg * Rh * 1.3, by + 4)], 8 * s)
        p.dot((hc[0], by - Rh * 0.3), 5 * s, GOLD)
    if "flower" in acc:
        fp = (hc[0] - sg * Rh * 0.55, hc[1] - Rh * 0.85)
        for a in range(5): p.dot((fp[0] + 7 * s * math.cos(a * 1.257), fp[1] + 7 * s * math.sin(a * 1.257)), 5 * s, GOLD)
    # face
    lk = max(-1, min(1, look))
    ex = hc[0] + lk * Rh * 0.42; sep = Rh * 0.36 * (1 - 0.5 * abs(lk)); ey = hc[1] - Rh * 0.08
    if eyes == "dot":
        for e in (-1, 1): p.dot((ex + e * sep, ey), 3.8 * s)
    elif eyes == "wide":
        for e in (-1, 1): p.circle((ex + e * sep * 1.15, ey), 7 * s, 3 * s, INK, fill=WHITE); p.dot((ex + e * sep * 1.15, ey), 2.6 * s)
    elif eyes == "bliss":
        for e in (-1, 1):
            c = (ex + e * sep, ey + 2 * s); p.line([(c[0] - 6 * s, c[1]), (c[0], c[1] - 5 * s), (c[0] + 6 * s, c[1])], 3.2 * s)
    if mouth == "smile":
        mc = (ex, hc[1] + Rh * 0.35); p.line([(mc[0] - 9 * s, mc[1] - 2 * s), (mc[0], mc[1] + 4 * s), (mc[0] + 9 * s, mc[1] - 2 * s)], 3.2 * s)
    elif mouth == "o":
        p.circle((ex, hc[1] + Rh * 0.4), 4.5 * s, 3 * s)
    J.update(hc=hc, R=Rh, hands=hands, neck=neck, hip=hip, sh=sh)
    return J

def bust(p, x, y, s, look, eyes="dot", acc=()):
    Rh = 30 * s
    p.line(p.bez((x - 52 * s, y + 70 * s), (x - 45 * s, y + 18 * s), (x + 45 * s, y + 18 * s), (x + 52 * s, y + 70 * s)), 7 * s)
    hc = (x, y - 18 * s)
    sg = 1 if look >= 0 else -1
    if "bun" in acc: p.dot((hc[0] - sg * Rh * 0.85, hc[1] - Rh * 0.6), Rh * 0.42)
    p.circle(hc, Rh, 6.5 * s, INK, fill=PAPER)
    if "hat" in acc:
        by = hc[1] - Rh * 0.55
        dome = [(hc[0] + Rh * 0.78 * math.cos(a), by - Rh * 0.85 * math.sin(a)) for a in np.linspace(0, math.pi, 20)]
        p.poly(dome, fill=INK, col=INK, w=3); p.line([(hc[0] - Rh * 1.2, by), (hc[0] + Rh * 1.2, by)], 7 * s)
    if "bob" in acc:
        pts = [(hc[0] + (Rh + 3 * s) * math.cos(a), hc[1] + (Rh + 3 * s) * math.sin(a)) for a in np.linspace(math.pi * 0.95, math.pi * 2.05, 24)]
        p.line(pts, 10 * s)
    lk = max(-1, min(1, look)); ex = hc[0] + lk * Rh * 0.42; sep = Rh * 0.36 * (1 - 0.5 * abs(lk))
    for e in (-1, 1):
        if eyes == "wide": p.circle((ex + e * sep * 1.15, hc[1] - 2), 6 * s, 2.6 * s, INK, fill=WHITE); p.dot((ex + e * sep * 1.15, hc[1] - 2 + 0), 2.2 * s)
        else: p.dot((ex + e * sep, hc[1] - 3 * s), 3.4 * s)
    return hc

# ---------------- scenery ----------------
def eiffel(p, x, base, h=560, col=LINE2):
    w = 5
    top = base - h; p1 = base - h * 0.27; p2 = base - h * 0.58
    p.line(p.bez((x - h * 0.22, base), (x - h * 0.1, base - h * 0.35), (x - h * 0.03, base - h * 0.7), (x - 4, top + h * 0.1)), w, col)
    p.line(p.bez((x + h * 0.22, base), (x + h * 0.1, base - h * 0.35), (x + h * 0.03, base - h * 0.7), (x + 4, top + h * 0.1)), w, col)
    p.line([(x, top), (x, top + h * 0.12)], w * 0.8, col)
    p.line([(x - h * 0.15, p1), (x + h * 0.15, p1)], w, col); p.line([(x - h * 0.07, p2), (x + h * 0.07, p2)], w, col)
    p.line(p.bez((x - h * 0.17, base), (x - h * 0.1, base - h * 0.2), (x + h * 0.1, base - h * 0.2), (x + h * 0.17, base)), w * 0.8, col)
    p.line([(x - h * 0.14, p1), (x + h * 0.07, p2)], 3, col + (150,)); p.line([(x + h * 0.14, p1), (x - h * 0.07, p2)], 3, col + (150,))

def lamppost(p, x, base, h=420, glow=0.0):
    p.line([(x, base), (x, base - h)], 6, LINE2); p.line([(x - 22, base), (x + 22, base)], 6, LINE2)
    p.rrect(x - 20, base - h - 50, x + 20, base - h, 6, 5, LINE2, WHITE)
    if glow > 0:
        p.poly([(x - 16, base - h), (x + 16, base - h), (x + 140, base), (x - 140, base)], fill=GOLD + (int(40 * glow),), w=0)
        p.dot((x, base - h - 25), 10, GOLD + (int(255 * glow),))

def moon(p, x, y, r=60):
    p.circle((x, y), r, 0, fill=GOLD + (230,)); p.circle((x + r * 0.45, y - r * 0.25), r * 0.9, 0, fill=PAPER)

def india_gate(p, x, base, s=1.0):
    c = LINE2; w = 6
    for sx in (-1, 1):
        x0, x1 = x + sx * 60 * s, x + sx * 175 * s
        p.line([(x0, base), (x0, base - 240 * s)], w, c); p.line([(x1, base), (x1, base - 330 * s)], w, c)
    p.line([(x - 190 * s, base - 330 * s), (x + 190 * s, base - 330 * s), (x + 190 * s, base - 400 * s), (x - 190 * s, base - 400 * s), (x - 190 * s, base - 330 * s)], w, c)
    p.line([(x + 60 * s * math.cos(a), base - 240 * s - 60 * s * math.sin(a)) for a in np.linspace(0, math.pi, 24)], w, c)
    p.line([(x - 175 * s, base - 300 * s), (x + 175 * s, base - 300 * s)], 3, c + (160,))
    dome = [(x + 70 * s * math.cos(a), base - 400 * s - 45 * s * math.sin(a)) for a in np.linspace(0, math.pi, 20)]
    p.line(dome, w, c); p.line([(x - 90 * s, base - 400 * s), (x + 90 * s, base - 400 * s)], w, c)

def auto(p, x, base, s=1.0):
    sil = [(x - 105 * s, base - 38 * s), (x + 100 * s, base - 38 * s), (x + 108 * s, base - 70 * s), (x + 78 * s, base - 128 * s)]
    sil += [(x + 75 * s + 95 * s * math.cos(a) - 95 * s, base - 128 * s - 50 * s * math.sin(a)) for a in np.linspace(0.3, math.pi * 0.62, 10)]
    sil += [(x - 60 * s, base - 182 * s), (x - 100 * s, base - 160 * s), (x - 112 * s, base - 110 * s)]
    p.poly(sil, fill=WHITE, col=INK, w=6)
    p.poly([(x - 105 * s, base - 40 * s), (x + 100 * s, base - 40 * s), (x + 106 * s, base - 68 * s), (x - 110 * s, base - 80 * s)], fill=GOLD + (220,), col=INK, w=4)
    p.poly([(x - 60 * s, base - 182 * s), (x + 20 * s, base - 178 * s), (x + 50 * s, base - 162 * s), (x - 100 * s, base - 160 * s)], fill=INK, col=INK, w=3)
    p.line([(x + 30 * s, base - 160 * s), (x + 30 * s, base - 80 * s)], 4); p.line([(x + 30 * s, base - 118 * s), (x + 82 * s, base - 120 * s)], 3, LINE2)
    for wx_ in (x - 68 * s, x + 74 * s):
        p.dot((wx_, base - 22 * s), 22 * s, INK); p.dot((wx_, base - 22 * s), 8 * s, PAPER)

def kite(p, x, y, t, s=1.0, ph=0):
    a = 0.18 * math.sin(t * 2.2 + ph); c, si = math.cos(a), math.sin(a)
    def R_(dx, dy): return (x + dx * c - dy * si, y + dx * si + dy * c)
    pts = [R_(0, -45 * s), R_(38 * s, 0), R_(0, 55 * s), R_(-38 * s, 0)]
    p.poly(pts, fill=GOLD + (210,), col=INK, w=4); p.line([R_(0, -45 * s), R_(0, 55 * s)], 2.5); p.line([R_(-38 * s, 0), R_(38 * s, 0)], 2.5)
    p.line(p.bez(R_(0, 55 * s), (x - 60 * s, y + 220 * s), (x + 80 * s, y + 330 * s)), 2, LINE2 + (160,))

def building(p, x0, x1, base, top, rows=4):
    p.line([(x0, base), (x0, top), (x1, top), (x1, base)], 4, LINE2 + (150,))
    for r in range(rows):
        yy = top + 30 + r * (base - top - 40) / rows
        for c in range(2):
            xx = x0 + (x1 - x0) * (0.28 + 0.44 * c); p.rrect(xx - 12, yy, xx + 12, yy + 22, 2, 3, LINE2 + (150,), None)

# ---------------- stamp ----------------
def make_stamp():
    im = Image.new("RGBA", (760, 260)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 750, 250], 26, outline=RED + (255,), width=14)
    d.rounded_rectangle([34, 34, 726, 226], 16, outline=RED + (255,), width=5)
    f = MON(118, "ExtraBold"); txt = "INTERDIT"; sp = 14
    tw = sum(d.textlength(c, font=f) for c in txt) + sp * (len(txt) - 1); x = 380 - tw / 2
    for ch in txt: d.text((x, 132), ch, font=f, fill=RED + (255,), anchor="lm"); x += d.textlength(ch, font=f) + sp
    rng = np.random.default_rng(3); a = np.asarray(im).copy(); m = rng.random(a.shape[:2]) < 0.10; a[..., 3][m] = (a[..., 3][m] * 0.3).astype(np.uint8)
    im = Image.fromarray(a).rotate(13, resample=Image.BICUBIC, expand=True)
    return im
STAMP = make_stamp()

# ---------------- scenes ----------------
def sc_paris(p, t, D, cont=False):
    T = t + (4 * BEAT if cont else 0)
    p.k = 1.0 + 0.04 * T / (7 * BEAT)
    ground(p); eiffel(p, 260, 1460, 600)
    top = bottle(p, 560, 1460, 400)
    wisp(p, top[0], top[1], top[0] - 60, top[1] - 330, T, amp=30, grow=ss(T / 1.2))
    wisp(p, top[0] + 6, top[1], top[0] + 90, top[1] - 260, T, amp=22, w0=6, grow=ss((T - 0.3) / 1.2), phase=1.3)
    if cont:
        u = ss(t / 0.6)
        J = fig(p, lerp(1000, 840, u), 1460, 1.0, look=-1, lean=-0.18 * ss((t - 0.5) / 0.4), eyes="bliss" if t > 0.8 else "dot",
                mouth="smile" if t > 0.8 else None, arms=((-0.2, -0.1), (0.3, 0.2)), legs=(0.16 * math.sin(t * 12) * (1 - u), -0.16 * math.sin(t * 12) * (1 - u)))
        if t > 0.7:
            hc = J["hc"]; wisp(p, top[0] + 20, top[1] + 30, hc[0] - 40, hc[1] + 5, t, amp=12, w0=5, grow=ss((t - 0.7) / 0.5), phase=2)
            for i in range(3):
                tt = t - 1.0 - i * 0.25
                if tt > 0: heart(p, hc[0] + 20 + i * 26, hc[1] - 60 - tt * 70, 11 * eob(tt / 0.3), GOLD + (int(255 * (1 - ss((tt - 0.6) / 0.4))),), 4)
    return p

def stamp_on(img, t, cont=False):
    t0 = 1.0
    if cont or t >= t0:
        u = 1 if cont else ss((t - t0) / 0.14)
        sc = lerp(1.5, 1.0, u) * 0.62; st = STAMP.resize((int(STAMP.width * sc * SS), int(STAMP.height * sc * SS)), Image.BICUBIC)
        a = st.getchannel("A").point(lambda v: int(v * (0.25 + 0.65 * u))); st.putalpha(a)
        img.paste(st, (int(560 * SS - st.width / 2), int(1230 * SS - st.height / 2)), st)

def sc_street(p, t, D):
    p.k = 1.0 + 0.03 * t / D
    ground(p); lamppost(p, 140, 1460, 430)
    wx = lerp(-80, 1180, t / (D * 0.92))
    watchers = [(270, 1460, 0.9, ("hat",)), (820, 1460, 0.9, ("bob",)), (540, 1460, 1.0, ())]
    for (x, yg, s, acc) in watchers[:2]:
        lk = max(-1, min(1, (wx - x) / 160)) if t < D * 0.92 else 1
        fig(p, x, yg, s, look=lk, acc=acc, arms=((-0.25, -0.15), (0.25, 0.15)))
    # wearer + trail
    ph = t * 9
    trail_y = 1460 - 200
    wisp(p, wx - 20, trail_y, wx - 520, trail_y + 10, t, amp=22, w0=10)
    fig(p, wx, 1460, 1.0, look=1, acc=("bob",), dress=WHITE, legs=(0.3 * math.sin(ph), -0.3 * math.sin(ph)),
        arms=((-0.3 * math.sin(ph), -0.3 * math.sin(ph)), (0.3 * math.sin(ph), 0.3 * math.sin(ph))))
    x, yg, s, acc = watchers[2]
    lk = max(-1, min(1, (wx - x) / 160))
    J = fig(p, x, yg, s, look=lk, arms=((-0.25, -0.15), (0.25, 0.15)))
    # thought bubbles after she passes
    for i, (x, yg, s, acc) in enumerate(watchers):
        tp = wx - x - 260
        if tp > 0:
            u = eob(tp / 160)
            hy = yg - 300 * s
            bx = x + 70 * s
            p.dot((x + 30 * s, hy + 18), 6 * u, INK); p.dot((x + 48 * s, hy - 10), 9 * u, INK)
            p.circle((bx + 20, hy - 70 * s), 52 * s * u, 4, INK, fill=WHITE)
            if u > 0.6:
                mh = (bx + 20, hy - 76 * s); r = 17 * s
                p.circle(mh, r, 4, INK, fill=PAPER)
                pts = [(mh[0] + (r + 2) * math.cos(a), mh[1] + (r + 2) * math.sin(a)) for a in np.linspace(math.pi * 0.95, math.pi * 2.05, 16)]
                p.line(pts, 6 * s); heart(p, mh[0] + 1, mh[1] + 36 * s, 7 * s, GOLD, 3)

def sc_atelier(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    # shelves
    for yy in (900, 1020):
        p.line([(120, yy), (480, yy)], 5, LINE2)
        for i in range(5):
            bx = 150 + i * 68; hh = 50 + (i % 3) * 14
            p.rrect(bx, yy - hh, bx + 34, yy, 6, 4, LINE2, WHITE); p.rrect(bx + 10, yy - hh - 14, bx + 24, yy - hh + 2, 2, 0, None, LINE2)
    # table
    p.line([(110, 1260), (500, 1260)], 8); p.line([(140, 1260), (140, 1460)], 6); p.line([(470, 1260), (470, 1460)], 6)
    top = bottle(p, 330, 1260, 150)
    wisp(p, top[0], top[1], top[0] + 10, top[1] - 230, t, amp=18, w0=6)
    # door
    p.line([(880, 1460), (880, 1040), (1040, 1040)], 6, LINE2)
    tin = 3 * BEAT
    look = -1 if t < tin + 0.15 else 1
    dropper = math.sin(t * 5) * 0.12 if t < tin else 0
    J = fig(p, 580, 1460, 1.0, look=look, acc=("bun",), dress=WHITE,
            arms=((-0.9, -1.7 + dropper), (-0.6, -1.3)) if t < tin + 0.15 else ((-0.3, -0.2), (0.5, 0.3)))
    if t < tin + 0.15:
        h = J["hands"][0]; p.line([(h[0], h[1] - 30), (h[0], h[1] + 20)], 5, LINE2); p.dot((h[0], h[1] + 26 + 10 * (t * 3 % 1)), 4, GOLD)
    if t > tin - 0.6:
        u = ss((t - (tin - 0.6)) / 0.7); ph = t * 9 * (1 - u)
        fig(p, lerp(1060, 800, u), 1460, 1.0, look=-1, acc=("hat",), legs=(0.28 * math.sin(ph), -0.28 * math.sin(ph)))
    if t > tin + 0.2:
        hc = J["hc"]; heart(p, hc[0] + 10, hc[1] - 90, 22 * eob((t - tin - 0.2) / 0.35), GOLD, 5)

def sc_engaged(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    J = fig(p, 230, 1460, 0.92, look=1, lean=0.12, acc=("bun",), dress=WHITE, arms=((-0.1, 0.0), (0.1, 0.0)))
    hc = J["hc"]; heart(p, hc[0] + 10, hc[1] - 90, 22, GOLD, 5, crack=ss((t - 0.5) / 0.6))
    A = fig(p, 610, 1460, 1.0, look=1, acc=("hat",), arms=((-0.3, -0.2), (0.9, 1.2)))
    B = fig(p, 800, 1460, 1.0, look=-1, acc=("bob", "flower"), dress=WHITE, arms=((-0.9, -1.2), (0.3, 0.2)))
    hx = (A["hands"][1][0] + B["hands"][0][0]) / 2; hy = (A["hands"][1][1] + B["hands"][0][1]) / 2
    tw = 0.5 + 0.5 * math.sin(t * 6); sparkle(p, hx + 6, hy - 30, 14 + 6 * tw, GOLD, 255, 4)
    heart(p, 705, 1080 - 6 * math.sin(t * 3), 20, GOLD, 5)

def sc_night(p, t, D):
    p.k = 1.0 + 0.05 * t / D
    ground(p); moon(p, 860, 860, 56)
    rng = random.Random(4)
    for i in range(14):
        x, y = rng.uniform(90, 990), rng.uniform(780, 1080); a = 0.5 + 0.5 * math.sin(t * 3 + i)
        if abs(x - 860) > 90 or abs(y - 860) > 90: p.dot((x, y), 3 + 1.5 * a, LINE2 + (int(120 + 100 * a),))
    lamppost(p, 150, 1460, 420, glow=1.0)
    u = ss((t - 0.9) / 1.0)
    E = fig(p, 430, 1460, 1.0, look=1, acc=("bun",), dress=WHITE, arms=((-0.3, -0.2), (lerp(1.1, 0.9, u), lerp(1.45, 1.3, u))))
    Hh = fig(p, 680, 1460, 1.0, look=-1, acc=("hat",), arms=((lerp(-0.4, -1.05, ss((t - 0.6) / 0.8)), lerp(-0.3, -1.4, ss((t - 0.6) / 0.8))), (0.3, 0.2)))
    a = E["hands"][1]; b = Hh["hands"][0]; pos = (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
    top = bottle(p, pos[0], pos[1] + 20, 70, label=False)
    wisp(p, top[0], top[1], top[0] - 10, top[1] - 150, t, amp=12, w0=4)

def sc_wedding(p, t, D):
    tf = 3 * BEAT
    frozen = t >= tf; tt = min(t, tf)
    p.k = 1.0 + 0.12 * ss(t / D)
    ground(p)
    # arch with bulbs
    cx, base, r = 540, 1460, 330
    arch = [(cx + r * math.cos(a), base - 260 - r * 0.9 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    p.line([(cx + r, base), (cx + r, base - 260)], 6, LINE2); p.line([(cx - r, base), (cx - r, base - 260)], 6, LINE2); p.line(arch, 6, LINE2)
    for i in range(13):
        a = math.pi * (i + 0.5) / 13; bx, by = cx + r * math.cos(a), base - 260 - r * 0.9 * math.sin(a)
        tw = 0.6 + 0.4 * math.sin(tt * 5 + i * 1.7)
        p.dot((bx, by + 16), 9, GOLD + (int(255 * tw),))
    lean = -0.32 * ss(tt / 1.6)
    Hh = fig(p, 470, 1460, 1.0, look=1, acc=("hat",), arms=((-0.3, -0.2), (0.4, 0.3)))
    hc = Hh["hc"]
    wisp(p, hc[0] + 20, hc[1] + 60, hc[0] + 150, hc[1] - 10, tt, amp=14, w0=6, grow=ss((tt - 0.4) / 0.8))
    B = fig(p, 615, 1460, 1.0, look=-1, lean=lean, acc=("veil", "flower"), dress=WHITE, eyes="wide" if frozen else "dot",
            arms=((-0.6, -1.1), (0.25, 0.1)))
    if frozen:
        u = eob((t - tf) / 0.25); hb = B["hc"]
        for k_, a in enumerate((-0.5, 0, 0.5)):
            d0, d1 = 52, 52 + 26 * u
            p.line([(hb[0] + d0 * math.sin(a), hb[1] - d0 * math.cos(a)), (hb[0] + d1 * math.sin(a), hb[1] - d1 * math.cos(a))], 6)

def sc_guests(p, t, D):
    p.k = 1.0
    # stage
    p.line([(330, 1100), (750, 1100)], 6, LINE2)
    Hh = fig(p, 500, 1100, 0.62, look=1, acc=("hat",)); fig(p, 585, 1100, 0.62, look=-1, lean=-0.3, acc=("veil",), dress=WHITE, eyes="wide")
    hc = Hh["hc"]
    # gold rings
    for i in range(4):
        rr = (t - i * 0.35) * 520
        if rr > 0: p.circle(hc, rr, 5, GOLD + (int(255 * max(0, 1 - rr / 900)),))
    seats = [(140, 1210, 0.95, 0.6, ("bun",)), (250, 1330, 1.05, -0.8, ()), (120, 1440, 1.1, -0.2, ("hat",)), (330, 1460, 1.1, 0.9, ("bob",)),
             (940, 1210, 0.95, -0.5, ("hat",)), (830, 1330, 1.05, 0.9, ("bob",)), (960, 1440, 1.1, 0.3, ()), (750, 1460, 1.1, -0.9, ("bun",))]
    for (x, y, s, l0, acc) in seats:
        dist = math.hypot(x - hc[0], y - hc[1]); turned = t * 520 > dist
        lk = max(-1, min(1, (hc[0] - x) / 120)) if turned else l0
        bust(p, x, y, s, lk, eyes="wide" if turned else "dot", acc=acc)

def sc_shop(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    x0, x1, top = 150, 900, 860
    p.line([(x0, 1460), (x0, top), (x1, top), (x1, 1460)], 6)
    p.rrect(x0 + 60, top + 30, x1 - 60, top + 120, 8, 5, INK, WHITE); p.text(((x0 + x1) / 2, top + 76), "Élise · Parfums", BOD, 52, INK)
    sc_ = [(x0 + 10 + i * 46, top + 150) for i in range(17)]
    p.line(p.bez((x0 - 10, top + 140), (x0 + 200, top + 200), (x1 - 200, top + 200), (x1 + 10, top + 140)), 5)
    # window
    p.rrect(x0 + 50, 1110, x0 + 390, 1360, 6, 5, INK, WHITE)
    for i in range(4): bottle(p, x0 + 95 + i * 80, 1350, 80, label=False, cap_col=LINE2, w=4)
    # door
    dx0, dx1 = 640, 820
    p.rrect(dx0, 1080, dx1, 1460, 4, 6, INK, WHITE); p.dot((dx1 - 26, 1280), 7)
    for i, (tb, ang) in enumerate(((0.7, 0.55), (1.35, -0.55))):
        if t >= tb:
            u = eob((t - tb) / 0.18); cx, cy = (dx0 + dx1) / 2, 1270; L = 170 * u; c, s_ = math.cos(ang), math.sin(ang)
            pts = [(cx - L * c - 16 * s_, cy - L * s_ + 16 * c), (cx + L * c - 16 * s_, cy + L * s_ + 16 * c), (cx + L * c + 16 * s_, cy + L * s_ - 16 * c), (cx - L * c + 16 * s_, cy - L * s_ - 16 * c)]
            p.poly(pts, fill=(214, 190, 150), col=INK, w=5)
            for e in (-1, 1): p.dot((cx + e * L * 0.8 * c, cy + e * L * 0.8 * s_), 5)
    # police
    hit = any(0 < t - tb < 0.15 for tb in (0.7, 1.35))
    fig(p, 950, 1460, 0.95, look=-1, acc=("cap",), arms=((-1.3, -2.2 if not hit else -1.4), (0.3, 0.2)))
    # formula paper floats away
    tv = 3.5 * BEAT
    if t > tv - 0.3:
        u = ss((t - tv + 0.3) / 1.4); px, py = lerp(320, 560, u), lerp(1230, 860, u); a = 1 - ss((u - 0.55) / 0.45)
        if a > 0.02:
            pts = [(px - 46, py - 60), (px + 46, py - 52), (px + 42, py + 60), (px - 50, py + 54)]
            p.poly(pts, fill=WHITE + (int(255 * a),), col=INK + (int(255 * a),), w=4)
            for k_ in range(4): p.line([(px - 30, py - 28 + k_ * 20), (px + 28, py - 26 + k_ * 20)], 3, LINE2 + (int(200 * a),))
            p.text((px, py - 44), "É", BODR, 22, INK + (int(255 * a),))
        if u > 0.4:
            rng = random.Random(9)
            for i in range(26):
                q = (u - 0.4) / 0.6; ang = rng.uniform(0, 6.28); sp = rng.uniform(60, 220)
                p.dot((px + math.cos(ang) * sp * q, py + math.sin(ang) * sp * q - 60 * q), 4 * (1 - q) + 1, GOLD + (int(255 * (1 - q)),))

def sc_delhi(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    building(p, 70, 230, 1460, 1150); building(p, 860, 1010, 1460, 1100)
    india_gate(p, 540, 1460, 1.0)
    kite(p, 250, 900, t, 1.0); kite(p, 830, 850, t, 0.8, 1.4)
    auto(p, lerp(1180, -150, t / D), 1460, 1.0)

def almirah(p, o, t, hold_bottle):
    x0, x1, y0, y1 = 130, 470, 840, 1460; xm = (x0 + x1) / 2
    p.rrect(x0, y0, x1, y1, 10, 6, INK, (226, 220, 208))
    for yy in (1000, 1180, 1340): p.line([(x0 + 12, yy), (x1 - 12, yy)], 5, LINE2)
    for i in range(3): p.rrect(150 + i * 4, 960 - i * 22, 280 - i * 4, 980 - i * 22, 6, 4, INK, (214, 180, 150) if i % 2 else (176, 60, 60))
    for i in range(2): p.rrect(320, 1150 - i * 24, 450, 1172 - i * 24, 6, 4, INK, (90, 120, 150) if i else (200, 170, 90))
    if not hold_bottle: bottle(p, 230, 1180, 120, label=True)
    for i in range(10):
        rng = random.Random(i); p.dot((rng.uniform(150, 450), rng.uniform(1010, 1170) + 6 * math.sin(t * 2 + i)), 2.5, LINE2 + (90,))
    # doors
    for side in (-1, 1):
        hx = x0 if side < 0 else x1; fx = lerp(xm, hx + side * 150, o); dy = 30 * o
        pts = [(hx, y0), (fx, y0 - dy), (fx, y1 + dy * 0.4), (hx, y1)]
        p.poly(pts, fill=(232, 228, 218), col=INK, w=6)
        hxh = lerp(xm - side * 22, fx - side * 22, 1) if o < 0.1 else fx - side * 20
        p.line([(hxh, 1120 - dy * 0.2), (hxh, 1190 - dy * 0.2)], 6)

def sc_almirah(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    o = ss((t - 0.2) / 0.7)
    grab = 1.7
    almirah(p, o, t, hold_bottle=t > grab)
    reach = ss((t - 1.0) / 0.6); back = ss((t - grab) / 0.6)
    a1 = lerp(-0.3, lerp(-1.55, -0.9, back), reach); a2 = lerp(-0.2, lerp(-1.5, -2.6, back), reach)
    J = fig(p, 640, 1460, 1.0, look=-1, acc=("pony",), dress=WHITE, arms=((a1, a2), (0.3, 0.2)), eyes="wide" if t > grab + 0.4 else "dot")
    if t > grab:
        h = J["hands"][0]; bottle(p, h[0], h[1] + 30, 90, label=True)
    tl = 3.5 * BEAT
    if t > tl:
        u = eob((t - tl) / 0.3); cx, cy, r = 830, 930, 125 * u
        p.circle((cx, cy), r, 0, fill=WHITE); p.circle((cx, cy), r, 8, GOLD)
        if u > 0.5:
            p.rrect(cx - 70 * u, cy - 80 * u, cx + 70 * u, cy + 80 * u, 6, 5, GOLDT, None)
            p.text((cx, cy - 2), "É", BODR, 130 * u, INK)
        p.line([(cx - r * 0.7, cy + r * 0.7), (cx - r * 1.25, cy + r * 1.25)], 10, GOLD)

def sc_spray(p, t, D):
    p.cx, p.cy = 540, 1200; p.k = 1.15 + 0.06 * t / D
    ground(p)
    J = fig(p, 560, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, arms=((0.3, 0.2), (1.25, lerp(-2.4, -2.6, ss((t - 0.4) / 0.2)))), eyes="bliss" if t > 0.8 else "dot")
    h = J["hands"][1]; top = bottle(p, h[0] + 10, h[1] + 34, 70, label=False)
    if t > 0.45:
        u = ss((t - 0.45) / 0.5); rng = random.Random(1)
        for i in range(30):
            q = min(1, (t - 0.45) / 0.6) * rng.uniform(0.4, 1); ang = rng.uniform(-2.3, -1.0)
            d = 30 + 220 * q; p.dot((top[0] + math.cos(ang) * d, top[1] + math.sin(ang) * d * 0.7), 3, GOLD + (int(255 * (1 - q * 0.8)),))
        for i in range(6):
            a = i * 1.047 + t * 0.4
            wisp(p, top[0], top[1], top[0] + 520 * math.cos(a), top[1] + 420 * math.sin(a), t, amp=40, w0=8, grow=ss((t - 0.55 - i * 0.05) / 0.9), phase=i)

def sc_buzz(p, t, D):
    p.cx, p.cy = 540, 1200; p.k = 1.15
    ground(p)
    for i in range(4):
        a = i * 1.57 + 0.4; wisp(p, 560, 1150, 560 + 460 * math.cos(a), 1150 + 380 * math.sin(a), t + 2, amp=30, w0=5, alpha=0.45, phase=i)
    buzz = (math.sin(t * 90) * 3) if (t % 0.9) < 0.45 and t > 0.25 else 0
    J = fig(p, 520, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, arms=((0.3, 0.2), (0.6, -1.7)), eyes="wide" if t > 0.3 else "dot")
    h = J["hands"][1]; px, py = h[0] + 8 + buzz, h[1] - 30
    p.rrect(px - 24, py - 42, px + 24, py + 42, 8, 5, INK, (40, 36, 32)); p.rrect(px - 17, py - 33, px + 17, py + 30, 3, 0, None, (255, 236, 190))
    if buzz:
        for e in (-1, 1):
            p.line([(px + e * 40, py - 22), (px + e * 52, py - 30)], 4); p.line([(px + e * 42, py + 4), (px + e * 56, py + 4)], 4); p.line([(px + e * 40, py + 28), (px + e * 52, py + 36)], 4)

def sc_phone(p, t, D):
    p.cx, p.cy = 540, 1100; p.k = 1.0 + 0.07 * ss(t / D)
    x0, x1, y0, y1 = 250, 830, 560, 1640
    p.rrect(x0, y0, x1, y1, 70, 14, INK, (250, 247, 240))
    p.rrect(470, y0 + 26, 610, y0 + 60, 18, 0, None, INK)
    p.line([(x0 + 8, y0 + 190), (x1 - 8, y0 + 190)], 3, LINE2 + (90,))
    p.circle((540, y0 + 120), 0, 0, fill=None)
    p.circle((350, y0 + 132), 36, 0, fill=(200, 194, 184)); p.text((350, y0 + 132), "?", MON, 40, WHITE)
    p.text((405, y0 + 118), "Unknown", lambda s: MON(s, "SemiBold"), 36, INK, anchor="lm")
    p.text((405, y0 + 158), "now", MON, 26, LINE2, anchor="lm")
    by = y0 + 300
    if t < 0.65:
        p.rrect(x0 + 40, by, x0 + 190, by + 80, 40, 0, None, (226, 220, 208))
        for i in range(3):
            a = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 10 - i * 0.9)); p.dot((x0 + 80 + i * 36, by + 40), 9, LINE2 + (int(255 * a),))
    else:
        u = eob((t - 0.65) / 0.25)
        p.rrect(x0 + 40, by, x0 + 40 + 430 * u, by + 110, 44, 0, None, (226, 220, 208))
        if u > 0.8: p.text((x0 + 80, by + 56), "Take it off. Now.", lambda s: MON(s, "SemiBold"), 44, INK, anchor="lm")
    p.rrect(x0 + 40, y1 - 120, x1 - 40, y1 - 60, 30, 3, LINE2 + (120,), None)

CARDS = {}
POST_SCENE = None
PROMO_WISPS = True
SCENES = dict(paris=lambda p, t, D: sc_paris(p, t, D), paris2=lambda p, t, D: sc_paris(p, t, D, True), street=sc_street, atelier=sc_atelier,
              engaged=sc_engaged, night=sc_night, wedding=sc_wedding, guests=sc_guests, shop=sc_shop, delhi=sc_delhi, almirah=sc_almirah,
              spray=sc_spray, buzz=sc_buzz, phone=sc_phone)

# ---------------- paper ----------------
def make_paper():
    rng = np.random.default_rng(7)
    lo = rng.normal(0, 1, (H // 16, W // 16)).astype(np.float32)
    lo = np.asarray(Image.fromarray(((lo * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)), np.float32) - 128
    yy, xx = np.mgrid[0:H, 0:W]; v = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2
    base = np.array(PAPER, np.float32)[None, None, :] * (1 - 0.09 * v[..., None]) + lo[..., None] * 0.12
    return base.clip(0, 255).astype(np.uint8)
PAPER_IMG = make_paper()
PAPER_SS = Image.fromarray(PAPER_IMG).resize((W * SS, H * SS), Image.BILINEAR)
GRAIN = [(np.random.default_rng(i).normal(0, 3.2, (H, W, 1))).astype(np.float32) for i in range(4)]

# ---------------- narration text ----------------
TFS = 62
def layout(segs):
    f = BOD(TFS); d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    sp = d.textlength(" ", font=f); lines = []; maxw = 900
    for si, (bo, txt) in enumerate(segs):
        words = []; gold = False
        for raw in txt.split(" "):
            w = raw
            st = w.startswith("*");
            if st: gold = True; w = w[1:]
            en = w.endswith("*") or w.endswith("*.")
            ww = w.replace("*", "")
            words.append((ww, gold, bo))
            if "*" in w: gold = False
        cur = []; cw = 0
        for wd in words:
            l = d.textlength(wd[0], font=f)
            if cur and cw + sp + l > maxw: lines.append((cur, cw, si)); cur = []; cw = 0
            cw = cw + (sp if cur else 0) + l; cur.append((wd, l))
        if cur: lines.append((cur, cw, si))
    lh = TFS * 1.32; gap = TFS * 0.45
    nseg_breaks = sum(1 for i in range(1, len(lines)) if lines[i][2] != lines[i - 1][2])
    tot = len(lines) * lh + nseg_breaks * gap; y = 470 - tot / 2
    out = []; idx = 0
    for i, (cur, cw, si) in enumerate(lines):
        if i and si != lines[i - 1][2]: y += gap
        x = W / 2 - cw / 2
        for (wd, l) in cur:
            out.append((x, y + lh / 2, wd[0], wd[1], wd[2])); x += l + sp
        y += lh
    return out
setup(PL)

def draw_text(img, pi, t):
    L = LAYOUTS[pi]
    if not L: return
    d = ImageDraw.Draw(img, "RGBA"); f = BOD(TFS)
    cnt = {}
    for (x, y, w, gold, bo) in L:
        n = cnt.get(bo, 0); cnt[bo] = n + 1
        t0 = bo * BEAT + 0.05 + n * 0.085
        u = ss((t - t0) / 0.22)
        if u <= 0: continue
        col = (GOLDT if gold else INK) + (int(255 * u),)
        yy = y + (1 - u) * 12
        if "-" in w:
            xx = x
            for j, part in enumerate(w.split("-")):
                if j: d.text((xx, yy), "-", font=BOD(TFS, 500, 11), fill=col, anchor="lm"); xx += f.getlength("-")
                d.text((xx, yy), part, font=f, fill=col, anchor="lm"); xx += f.getlength(part)
        else:
            d.text((x, yy), w, font=f, fill=col, anchor="lm")

NEXT = ("Part 2", "tomorrow.", "FOLLOW SO YOU DON’T MISS IT")
def draw_part2(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.3)
    d.text((W / 2, 880), NEXT[0], font=BOD(150, 600), fill=GOLDT + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.35) / 0.3); d.text((W / 2, 1030), NEXT[1], font=BOD(110), fill=INK + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.9) / 0.3); f = MON(34, "Medium"); txt = NEXT[2]
    d.text((W / 2, 1180), txt, font=f, fill=LINE2 + (int(255 * u3),), anchor="mm")
    if txt: d.line([(W / 2 - 60 * u3, 1240), (W / 2 + 60 * u3, 1240)], fill=GOLD + (int(255 * u3),), width=3)

_SPR = {}
def spr(name, h):
    k = (name, h)
    if k not in _SPR:
        im = Image.open(R + "assets/cutouts/" + name).convert("RGBA"); im = im.crop(im.getbbox())
        _SPR[k] = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return _SPR[k]

PROMO = [("derossa.png", 600, 540, 0.0)]
def draw_promo(img, t):
    for (fn, hh, cx, dl) in PROMO:
        b = spr(fn, hh); u = ss((t - dl) / 0.5)
        if u <= 0: continue
        x = int(cx - b.width / 2); y = 1430 - b.height + int((1 - u) * 40)
        sh = Image.new("RGBA", img.size); ImageDraw.Draw(sh).ellipse([cx - b.width * 0.48, 1405, cx + b.width * 0.48, 1455], fill=(40, 30, 20, int(90 * u)))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); img.paste(sh, (0, 0), sh)
        bb = b.copy(); bb.putalpha(b.getchannel("A").point(lambda v: int(v * u))); img.paste(bb, (x, y), bb)

def draw_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.4)
    lg = spr("logo_gold.png", 230); l2 = lg.copy(); l2.putalpha(lg.getchannel("A").point(lambda v: int(v * u)))
    img.paste(l2, ((W - lg.width) // 2, 620), l2)
    u2 = ss((t - 0.25) / 0.4)
    f = MON(30, "Medium"); d.text((W / 2, 900), "PARIS-INSPIRED FRAGRANCES", font=f, fill=LINE2 + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.7) / 0.4)
    d.line([(W / 2 - 70, 990), (W / 2 + 70, 990)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1075), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")
    d.text((W / 2, 1145), "and find the one they’ll remember", font=BOD(46), fill=GOLDT + (int(255 * u3),), anchor="mm")

# ---------------- frame ----------------
def plate_at(t):
    b = t / BEAT
    for i in range(len(PL) - 1, -1, -1):
        if b >= STARTS[i] - 1e-6: return i, t - STARTS[i] * BEAT
    return 0, t

def render(fi):
    t = fi / FPS; pi, lt = plate_at(t); name, beats, _ = PL[pi]; D = beats * BEAT
    if name in SCENES:
        im = PAPER_SS.copy(); p = Pen(im)
        if name in ("paris", "paris2"):
            T0 = 1.0
            if name == "paris" and 0 < lt - T0 < 0.22:
                q = 1 - (lt - T0) / 0.22; p.ox = 9 * q * math.sin(lt * 140); p.oy = 7 * q * math.cos(lt * 110)
        if name == "shop":
            for tb in (0.7, 1.35):
                if 0 < lt - tb < 0.18: q = 1 - (lt - tb) / 0.18; p.ox = 6 * q * math.sin(lt * 150); p.oy = 5 * q * math.cos(lt * 120)
        SCENES[name](p, lt, D)
        if name in ("paris", "paris2"): stamp_on(im, lt, name == "paris2")
        im = im.resize((W, H), Image.LANCZOS)
        if POST_SCENE: im = POST_SCENE(im, pi, fi)
    else:
        im = Image.fromarray(PAPER_IMG.copy())
        if name in CARDS: CARDS[name](im, lt)
        elif name == "part2": draw_part2(im, lt)
        elif name == "promo": draw_promo(im, lt)
        elif name == "end": draw_end(im, lt)
    if name == "promo" and PROMO_WISPS:  # drawn gold wisps over the real bottle at final res
        ov = Image.new("RGBA", (W * SS, H * SS)); p = Pen(ov)
        for i in range(3):
            a = -1.9 + i * 0.6; wisp(p, 540, 900, 540 + 380 * math.cos(a), 900 + 380 * math.sin(a), lt, amp=34, w0=7, grow=ss((lt - 0.3 - i * 0.12) / 0.8), phase=i)
        for i, (x, y) in enumerate(((300, 980), (790, 1050), (760, 840))):
            a = ss((lt - 0.6 - i * 0.2) / 0.3) * (0.6 + 0.4 * math.sin(lt * 5 + i)); sparkle(p, x, y, 16, GOLD, int(255 * a), 4)
        ov = ov.resize((W, H), Image.LANCZOS); im = im.convert("RGBA"); im.alpha_composite(ov); im = im.convert("RGB")
    draw_text(im, pi, lt)
    a = np.asarray(im, np.float32) + GRAIN[0]
    return a.clip(0, 255).astype(np.uint8).tobytes()

def run(out):
    from multiprocessing import Pool
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for i, b in enumerate(pool.imap(render, range(NF), chunksize=8)):
            ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print("done", TOTAL)

def stills(ts, tag="st"):
    for tt in ts:
        Image.frombytes("RGB", (W, H), render(int(tt * FPS))).save(f"/tmp/{tag}_{tt:05.2f}.jpg", quality=88)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in [float(x) for x in sys.argv[2:]]:
            fi = int(tt * FPS); Image.frombytes("RGB", (W, H), render(fi)).save(f"/tmp/st_{tt:05.2f}.jpg", quality=88)
        sys.exit()
    from multiprocessing import Pool
    out = OUT + "story_p1_silent.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for i, b in enumerate(pool.imap(render, range(NF), chunksize=8)):
            ff.stdin.write(b)
            if i % 200 == 0: print(i, NF, flush=True)
    ff.stdin.close(); ff.wait(); print("done", TOTAL)
