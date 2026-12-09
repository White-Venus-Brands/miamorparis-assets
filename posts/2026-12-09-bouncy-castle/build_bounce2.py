# v2: continuous-camera physics reel. 10,000 ft -> indestructible bouncy castle -> Mi Amor Paris (9 Dec 2026)
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-09-bouncy-castle")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
from build_bounce import cloud, plane, dial, skydiver, fan, jet, storefront, delhi_row, arrow, grid

def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def spring(t, f=14, d=5): return 0 if t <= 0 else 1 - math.exp(-d * t) * math.cos(f * t)
def wob(t, a=0.25, f=16, d=4.5): return 0 if t <= 0 else a * math.exp(-d * t) * math.sin(f * t)

S = {}  # plate starts (design seconds), filled after setup
def T0(name): return S[name]

# ---------------- castle with squash + glow ----------------
CG = (240, 220, 168)
def castle(p, cx, base, s=1.0, k=1.0, glow=0.0, pop=0.0):
    W_ = 300 * s * (1 + 0.18 * (1 - k))
    if pop > 0:
        h = 70 * s
        pts = [(cx - W_, base)] + [(cx - W_ + i * 2 * W_ / 12, base - h - (18 if i % 2 else 0) * s) for i in range(13)] + [(cx + W_, base)]
        p.poly(pts, fill=(236, 214, 160), col=INK, w=6); return
    H = 260 * s * k
    parts = [("r", cx - W_, base - H + 40 * s * k, cx + W_, base, 30 * s, CG)]
    for i, tx in enumerate((cx - W_, cx - W_ / 3, cx + W_ / 3, cx + W_)):
        th = (H + 60 * s * k) if i in (0, 3) else H + 10 * s * k
        parts.append(("r", tx - 40 * s, base - th, tx + 40 * s, base, 30 * s, (250, 246, 236) if i % 2 else GOLD))
    parts.append(("r", cx - W_ - 20 * s, base - 70 * s * k, cx + W_ + 20 * s, base, 30 * s, (250, 246, 236)))
    if glow > 0:
        for (_, a, b, c, d, r, f) in parts: p.rrect(a - 8, b - 8, c + 8, d, r + 8, 0, None, GOLD + (int(90 * glow),))
    for j, (_, a, b, c, d, r, f) in enumerate(parts):
        p.rrect(a, b, c, d, r, 6, INK, f)
        if 1 <= j <= 4: p.dot(((a + c) / 2, b - 6), 16 * s, RED)
        if j == 0: p.line(p.bez((cx - 90 * s, base), (cx - 90 * s, base - 150 * s * k), (cx + 90 * s, base - 150 * s * k), (cx + 90 * s, base)), 6)
    for i in range(7):
        xx = cx - W_ + 40 + i * (2 * W_ - 80) / 6; p.line([(xx, base - 64 * s * k), (xx, base - 6)], 3, LINE2)
    return base - H  # top of the bouncing floor area

def badge(p, x, y, txt, u, sz=40):
    if u <= 0: return
    f = MON(sz, "ExtraBold"); w = f.getlength(txt) + 60
    sc = eob(u); a = int(255 * min(1, u * 2))
    p.rrect(x - w / 2 * sc, y - 36 * sc, x + w / 2 * sc, y + 36 * sc, 36 * sc, 5, INK + (a,), GOLD + (a,))
    if u > 0.5: p.text((x, y), txt, lambda s: MON(s, "ExtraBold"), sz * sc, INK + (a,))

def speedlines(p, x, y, n, length, a, t, vertical=True, spread=260):
    rng = random.Random(3)
    for i in range(n):
        ox = rng.uniform(-spread, spread); oy = (rng.uniform(0, 900) - t * 2600) % 900 - 450
        if vertical and y + oy < 740: continue
        if vertical: p.line([(x + ox, y + oy), (x + ox, y + oy + length)], 3, LINE2 + (int(a * rng.uniform(80, 180)),))
        else: p.line([(x + oy, y + ox * 0.6), (x + oy + length, y + ox * 0.6)], 3, LINE2 + (int(a * rng.uniform(80, 180)),))

def cloud(p, x, y, s=1.0, a=255):
    bumps = [(-80, 0, 38), (-35, -22, 52), (20, -30, 60), (72, -8, 44), (105, 10, 30)]
    for (dx, dy, r) in bumps: p.circle((x + dx * s, y + dy * s), r * s + 4, 0, fill=LINE2 + (int(a * 0.85),))
    p.rrect(x - 112 * s - 4, y - 4, x + 130 * s + 4, y + 34 * s + 4, 20 * s, 0, None, LINE2 + (int(a * 0.85),))
    for (dx, dy, r) in bumps: p.circle((x + dx * s, y + dy * s), r * s, 0, fill=WHITE + (a,))
    p.rrect(x - 112 * s, y, x + 130 * s, y + 34 * s, 18 * s, 0, None, WHITE + (a,))

# ---------------- the fall (plates jump .. pilot), one continuous camera ----------------
CL = [((390, 770, 960, 600)[i % 4] + random.Random(i).uniform(-40, 40), i * 2600 / 10 + random.Random(i + 50).uniform(0, 120), random.Random(i + 99).uniform(0.8, 1.2)) for i in range(10)]

def scroll(T):
    x = max(0.0, T - 1.0); a = 2.5; v = 950
    return v * x * x / (2 * a) if x < a else v * a / 2 + v * (x - a)

def fall_world(p, T, show_diver=True, hud=True, castle_k=1.0, draw_castle=True):
    gp = eout((T - T0("minute")) / (T0("castle") - T0("minute")))  # ground approach
    gp = min(gp, 1.0)
    groundY = lerp(2700, 1460, gp)
    # sky: clouds stream up, fade as the city arrives
    ca = 1 - ss((T - T0("minute") - 1.0) / 2.0)
    if ca > 0.01:
        Sc = scroll(T)
        for (x, wy, sc) in CL:
            y = (wy - Sc * sc) % 2600 - 300
            if y < 800 or y > 1700: continue
            ea = min(1, (y - 800) / 120)
            cloud(p, x, y, sc * 1.15, int(230 * ca * ea))
    # city + castle
    if gp > 0:
        p.cx, p.cy = 540, 1460
        kk = p.k
        p.k = lerp(0.6, 1.0, gp)
        p.oy = groundY - 1460
        delhi_row(p, 1460, -40); ground(p, 1460, 20, 1060)
        fan(p, 160, 1460, T); p.line(p.bez((220, 1420), (260, 1440), (300, 1430), (330, 1420)), 10, LINE2)
        if draw_castle: castle(p, 560, 1460, 1.0, k=castle_k)
        p.k = kk; p.oy = 0; p.cx, p.cy = 540, 1150
    # diver
    x = 560 + 18 * math.sin(T * 0.9)
    if T < 1.0: y = 930
    else: y = lerp(1000, 1150, eout((T - T0("minute") - 1.5) / (T0("castle") - T0("minute") - 1.5)))
    frz = ss((T - T0("castle") - 1.2) / 1.0)
    y += 12 * frz * math.sin(T * 1.5)
    va = 1 - frz
    if T > 1.2 and va > 0.05: speedlines(p, x, 1000, 22, 120, va * min(1, (T - 1.2) / 1.5), T)
    if show_diver and T >= 1.0:
        skydiver(p, x, y, 0.72, T * (1 - 0.85 * frz), face="wide" if T > T0("castle") else "dot")
    D = {"x": x, "y": y}
    if not hud: return D
    # altimeter
    ua = eob((T - 2.2) / 0.5) * (1 - ss((T - T0("gforce")) / 0.3))
    if ua > 0.01:
        bx = 1010 + (1 - ua) * 120
        p.line([(bx, 760), (bx, 1440)], 6, INK + (int(255 * min(1, ua)),))
        for i in range(6): p.line([(bx - 14, 760 + i * 136), (bx, 760 + i * 136)], 4, INK)
        alt = 10000 * (1 - min(1, max(0, (T - 1.0) / (T0("castle") - 1.0)) ** 0.95))
        my = lerp(760, 1440, 1 - alt / 10000)
        p.dot((bx, my), 13, GOLD); p.text((bx - 24, my), f"{alt:,.0f} ft", lambda s: MON(s, "Bold"), 28, INK, anchor="rm")
    # speed dial
    us = eob((T - T0("terminal") - 0.1) / 0.5) * (1 - ss((T - T0("gforce") - 0.2) / 0.4))
    if us > 0.01:
        v = 200 * ss((T - T0("terminal") - 0.3) / 3.2)
        p.cx, p.cy = 200, 880; kk = p.k; p.k = us
        dial(p, 200, 880, 100, v / 240, "", f"{v:.0f}", "km/h")
        p.k = kk; p.cx, p.cy = 540, 1150
    # drag arrows
    ud = eob((T - T0("drag") - 0.1) / 0.4) * (1 - ss((T - T0("minute") + 0.1) / 0.3))
    if ud > 0.01:
        arrow(p, (x, y + 10), (x, y + 10 + 180 * ud), 9, INK); p.text((x + 40, y + 170), "gravity", BOD, 40, INK, anchor="lm")
        arrow(p, (x, y - 250), (x, y - 250 - 150 * ud), 9, GOLD); p.text((x + 40, y - 360), "air", BOD, 40, GOLDT, anchor="lm")
    # timer
    ut = eob((T - T0("minute") - 0.1) / 0.5) * (1 - ss((T - T0("gforce") - 0.2) / 0.4))
    if ut > 0.01:
        secs = min(59, int(max(0, (T - T0("minute")) / (T0("gforce") - T0("minute"))) * 58) + 1)
        bx = 200 - (1 - ut) * 300
        p.rrect(bx - 120, 1010, bx + 120, 1110, 18, 6, INK, WHITE); p.text((bx, 1060), f"0:{secs:02d}", lambda s: MON(s, "Bold"), 62, INK)
    # thought bubble
    ub = eob((T - T0("choices") - 0.2) / 0.4) * (1 - ss((T - T0("castle") + 0.1) / 0.3))
    if ub > 0.01:
        p.dot((x + 70, y - 260), 9 * ub); p.dot((x + 100, y - 300), 13 * ub)
        p.rrect(x + 60 - 10, y - 470, x + 60 + 330 * ub, y - 320, 60 * ub, 5, INK, WHITE)
        if ub > 0.8:
            p.text((x + 225, y - 418), "should’ve taken", BOD, 38, INK); p.text((x + 225, y - 370), "the stairs", BOD, 38, GOLDT)
    # fan callout
    uf = eob((T - T0("castle") - 1.0) / 0.4) * (1 - ss((T - T0("gforce") + 0.1) / 0.3))
    if uf > 0.01:
        p.text((190, 1240), "one small fan", BOD, 42, GOLDT + (int(255 * min(1, uf)),)); arrow(p, (170, 1270), (165, 1330), 5, GOLD)
    # distance bracket + g dial
    ug = eob((T - T0("gforce") - 0.3) / 0.4) * (1 - ss((T - T0("pop") + 0.15) / 0.25))
    if ug > 0.01:
        bx = 985; p.line([(bx, y + 40), (bx, 1400)], 4, GOLD); p.line([(bx - 16, y + 40), (bx + 16, y + 40)], 4, GOLD); p.line([(bx - 16, 1400), (bx + 16, 1400)], 4, GOLD)
        p.text((bx - 20, (y + 1400) / 2), "1.5 m", lambda s: MON(s, "Bold"), 32, GOLDT, anchor="rm")
        g = 100 * ss((T - T0("gforce") - 2.3) / 1.0)
        p.cx, p.cy = 200, 880; kk = p.k; p.k = ug
        dial(p, 200, 880, 110, g / 110, "", f"{g:.0f} g", "")
        p.k = kk; p.cx, p.cy = 540, 1150
    # pilot inset
    uj = eob((T - T0("pilot") - 0.1) / 0.4) * (1 - ss((T - T0("pop") + 0.15) / 0.25))
    if uj > 0.01:
        c = (210, 1180); r = 120 * uj
        p.circle(c, r, 6, INK, fill=WHITE)
        if uj > 0.7:
            jet(p, c[0] - 10, c[1] - 30, 0.42); p.text((c[0], c[1] + 60), "9 g", lambda s: MON(s, "Bold"), 44, INK)
    return D

def s_fall(name):
    def f(p, t, D): fall_world(p, T0(name) + t)
    return f

def s_jump(p, t, D):
    p.k = 1.0
    fall_world(p, t, show_diver=t >= 1.0)
    px = lerp(-200, 1300, t / 4.0)
    plane(p, px, 820 - 60 * eout(t), 1.15)
    if t < 1.0:
        u = eout(t / 1.0); fig(p, px + 10, 920, 0.5, look=1, eyes="dot", arms=((-2.4, -2.8), (2.4, 2.8))) if t > 0.6 else None

def s_pop(p, t, D):
    T = T0("pop")
    if t < 0.32:
        u = t / 0.32
        fall_world(p, T, show_diver=False, hud=False, castle_k=1 - 0.4 * u * u)
        skydiver(p, 560, lerp(1160, 1260, u * u), 0.72, T, face="wide")
    else:
        fall_world(p, T, show_diver=False, hud=False, draw_castle=False)
        p.cx, p.cy = 540, 1460
        u = ss((t - 0.32) / 0.5)
        castle(p, 560, 1460, 1.0, pop=1)
        rng = random.Random(7)
        for i in range(14):
            a = rng.uniform(0, 6.28); d = 80 + 300 * eout((t - 0.32) / 0.7)
            p.circle((560 + d * math.cos(a), 1330 + d * 0.55 * math.sin(a)), 50 * (1 - u * 0.6), 0, fill=(226, 220, 208, int(255 * (1 - u))))
        if t > 0.4: p.text((560, 1060), "POP.", lambda s: MON(s, "ExtraBold"), 120 * eob((t - 0.4) / 0.3), RED)

def s_rewind(p, t, D):
    tr = 1.5
    if t < tr:
        u = ss(t / tr); T = lerp(T0("pop") - 0.1, T0("castle") - 2.5, u)
        fall_world(p, T, hud=False)
        for i in range(7):
            yy = 760 + i * 120 + 40 * math.sin(t * 40 + i); p.line([(40, yy), (1040, yy)], 3, LINE2 + (70,))
        p.text((180, 820), "◀◀", MON, 90, INK)
    else:
        tt = t - tr
        delhi_row(p, 1460, -40); ground(p, 1460, 20, 1060); fan(p, 160, 1460, t); p.line(p.bez((220, 1420), (260, 1440), (300, 1430), (330, 1420)), 10, LINE2)
        castle(p, 560, 1460, 1.0, glow=ss(tt / 0.6) * (0.75 + 0.25 * math.sin(tt * 6)))
        rng = random.Random(4)
        for i in range(10):
            ph = (tt * 1.6 + rng.uniform(0, 1)) % 1; sx = rng.uniform(260, 860); sy = rng.uniform(1100, 1420)
            sparkle(p, sx, sy, 16 * math.sin(math.pi * ph), GOLD, int(255 * math.sin(math.pi * ph)), 4)
        badge(p, 560, 1010, "INDESTRUCTIBLE", ss((tt - 0.5) / 0.35))

def s_tough(p, t, D):
    p.cx, p.cy = 540, 1250; p.k = 1.0 + 0.05 * t / D
    ground(p)
    fl = spring(t - 0.2, 12, 5)
    J = fig(p, 540, 1460, 1.25, look=0, mouth="smile", arms=((-1.9, lerp(-0.6, -3.0, fl)), (1.9, lerp(0.6, 3.0, fl))), legs=(0.25, -0.25))
    for i in range(10):
        a = i * 0.63 + t; r = 260 + 20 * math.sin(t * 4 + i)
        sparkle(p, 540 + r * math.cos(a), 1220 + r * 1.1 * math.sin(a), 12, GOLD, int(200 * ss(t / 0.4)), 3)
    badge(p, 540, 900, "ALSO INDESTRUCTIBLE", ss((t - 0.3) / 0.35), 34)

def s_throw(p, t, D):
    p.k = 1.0
    gp = eout((t - 1.2) / 1.45)
    if gp > 0:
        p.cx, p.cy = 540, 1460; p.k = lerp(0.6, 1.0, gp); p.oy = lerp(2700, 1460, gp) - 1460
        delhi_row(p, 1460, -40); ground(p, 1460, 20, 1060); fan(p, 160, 1460, t); castle(p, 560, 1460, 1.0, glow=0.6)
        p.k = 1.0; p.oy = 0; p.cx, p.cy = 540, 1150
    px = lerp(-250, 1300, t / 2.0); plane(p, px, 800, 1.0)
    if t > 0.5:
        y = lerp(860, 1150, eout((t - 0.5) / 2.1)); speedlines(p, 560, 1000, 30, 200, 1.0, t * 1.6)
        skydiver(p, 560, y, 0.72, t * 2, face="wide")
    p.rrect(70, 760, 230, 830, 30, 5, INK, WHITE); p.text((150, 795), "×20 ▶▶", lambda s: MON(s, "Bold"), 30, INK)

def land_frame(p, k, glow, t, diver_y=None, show=True):
    ground(p); delhi_row(p, 1460, -40); ground(p, 1460, 20, 1060); fan(p, 160, 1460, t)
    top = castle(p, 560, 1460, 1.0, k=k, glow=glow)
    return top

def s_land(p, t, D):
    p.cx, p.cy = 540, 1300; p.k = 1.0 + 0.1 * ss(t / D)
    if t < 0.3:
        u = t / 0.3; land_frame(p, 1.0, 0.6, t); skydiver(p, 560, lerp(1150, 1240, u * u), 0.72, t, face="wide")
    else:
        u = ss((t - 0.3) / 0.45); k = lerp(1.0, 0.38, u) + 0.03 * math.sin(t * 20) * (1 - u)
        top = land_frame(p, k, 0.6, t)
        fig(p, 560, top + 40, 0.72 * lerp(1, 0.85, u), look=0, eyes="wide", mouth="o", legs=(0.9, -0.9), arms=((-1.6, -2.2), (1.6, 2.2)))
        for i in range(3):
            r = 120 + 260 * ((t - 0.3 + i * 0.25) % 1.0); a = int(160 * (1 - ((t - 0.3 + i * 0.25) % 1.0)))
            p.line([(560 + r * math.cos(q), 1440 + 0.25 * r * math.sin(q)) for q in np.linspace(math.pi, 2 * math.pi, 30)], 4, GOLD + (a,))

def s_energy(p, t, D):
    p.cx, p.cy = 540, 1300; p.k = 1.1
    tr = 3 * BEAT
    if t < tr:
        k = 0.38 + 0.015 * math.sin(t * 30); g = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(t * 7))
        top = land_frame(p, k, g, t)
        fig(p, 560, top + 40, 0.62, look=0, eyes="wide", mouth="o", legs=(0.9, -0.9), arms=((-1.6, -2.2), (1.6, 2.2)))
        for i in range(8):
            a = i * 0.785 + t * 2; r = 330 - 60 * ((t * 1.5 + i * 0.125) % 1)
            p.dot((560 + r * math.cos(a), 1330 + 0.4 * r * math.sin(a)), 7, GOLD + (int(200 * ((t * 1.5 + i * 0.125) % 1)),))
    else:
        tt = t - tr
        k = 0.38 + 0.62 * spring(tt, 18, 4)
        top = land_frame(p, k, 0.6 * (1 - ss(tt / 0.6)), t)
        y = top + 40 - 2600 * (tt ** 1.6)
        stretch = min(1.6, 1 + 2 * tt)
        if y > 400:
            fig(p, 560, y, 0.62 * stretch, look=0, eyes="wide", mouth="o", legs=(0.15, -0.15), arms=((-3.0, -3.1), (3.0, 3.1)))
            speedlines(p, 560, y - 200, 18, 220, 1.0, tt * 3)

def s_over(p, t, D):
    p.k = 1.0
    pan = 1500 * eout(t / (D - 0.3))
    # far skyline (slow)
    for i in range(10):
        x = (i * 180 - pan * 0.25) % 1900 - 300; h = 160 + (i * 53) % 120
        p.rrect(x, 1460 - h, x + 140, 1460, 4, 3, LINE2 + (90,), None)
    # near row (fast)
    for i, (w_, h_) in enumerate(((160, 280), (140, 340), (190, 250), (150, 320), (170, 270), (140, 300), (180, 260), (150, 330))):
        x = 240 + i * 190 - pan * 0.9
        p.line([(x, 1460), (x, 1460 - h_), (x + w_, 1460 - h_), (x + w_, 1460)], 5, LINE2)
        if i == 2:
            p.rrect(x - 10, 1460 - h_ - 70, x + 220, 1460 - h_ - 10, 8, 4, INK, WHITE); p.text((x + 105, 1460 - h_ - 40), "LAJPAT NAGAR", lambda s: MON(s, "Bold"), 26, INK)
    ground(p, 1460, 20, 1060)
    sx = 1180 - pan * 0.9 + 900 * 0.9 * 1.0
    storefront(p, sx - 380, sx + 380, 1460, 900, door_open=spring(t - 3.25, 10, 5) * (1 if t > 3.25 else 0))
    # diver arc to the door
    u = min(1, t / 3.3)
    x = lerp(300, sx + 225, eout(u) if u < 1 else 1); y = lerp(820, 1330, u ** 1.7) - 200 * math.sin(math.pi * u) * (1 - u)
    pts = [(lerp(300, sx + 225, eout(q)), lerp(820, 1330, q ** 1.7) - 200 * math.sin(math.pi * q) * (1 - q)) for q in np.linspace(max(0, u - 0.35), u, 16)]
    if len(pts) > 1 and t < 3.4: p.line(pts, 6, GOLD + (170,))
    if t < 3.35: fig(p, x, y, 0.55, look=1, lean=t * 5, legs=(0.6, -0.6), arms=((-2.4, -2.8), (2.4, 2.8)), eyes="wide", mouth="o")

def bottle_rot(p, cx, by, h, ang, cap=INK):
    c, s_ = math.cos(ang), math.sin(ang)
    def R(dx, dy): return (cx + dx * c - dy * s_, by + dx * s_ + dy * c)
    bw, bh = 0.62 * h, 0.6 * h
    p.poly([R(-bw / 2, 0), R(bw / 2, 0), R(bw / 2, -bh), R(-bw / 2, -bh)], fill=WHITE, col=INK, w=4)
    p.poly([R(-0.1 * h, -bh), R(0.1 * h, -bh), R(0.1 * h, -bh - 0.08 * h), R(-0.1 * h, -bh - 0.08 * h)], fill=WHITE, col=INK, w=3)
    p.poly([R(-0.15 * h, -bh - 0.07 * h), R(0.15 * h, -bh - 0.07 * h), R(0.15 * h, -bh - 0.3 * h), R(-0.15 * h, -bh - 0.3 * h)], fill=cap, w=0)

def shelves(p, t, hit=0.9, tip=None):
    for (sx0, sx1) in ((80, 420), (660, 1000)):
        for j, yy in enumerate((930, 1100, 1270)):
            p.line([(sx0, yy), (sx1, yy)], 6, LINE2)
            for i in range(5):
                bx = sx0 + 34 + i * 68; h = 56 + ((i + j) % 2) * 14
                a = wob(t - hit - 0.05 * i - 0.08 * j, 0.22, 17, 3.5)
                if tip and (sx0, j, i) == tip[0]: a = tip[1]
                bottle_rot(p, bx, yy, h, a, GOLD if (i + j) % 2 else INK)

def s_shelves(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    t2 = 2.5 * BEAT
    tipa = 0.0
    if t > t2 - 0.3:
        q = t - (t2 - 0.3); tipa = 0.62 * math.exp(-1.6 * q) * math.sin(5.5 * q) if q < 2.5 else 0
    shelves(p, t, tip=((660, 0, 4), tipa))
    u = min(1, t / 1.1); x = lerp(-100, 540, eout(u)); roll = (1 - eout(u)) * 9
    if u < 1:
        fig(p, x, 1460 - 60 * math.sin(math.pi * u), 0.8, look=1, lean=roll, legs=(1.0, 0.3), arms=((-2.0, -1.0), (2.0, 1.0)), eyes="wide", mouth="o")
    else:
        fig(p, 540, 1460, 0.8, look=0, eyes="wide" if t < t2 else "dot", legs=(1.35, -1.35), lean=0, arms=((-0.9, 0.3), (0.9, -0.3)))
        for i in range(3):
            a = t * 4 + i * 2.1; p.dot((540 + 50 * math.cos(a), 1460 - 290 + 14 * math.sin(a)), 7, GOLD)

def s_smell(p, t, D):
    p.k = 1.0 + 0.05 * t / D
    ground(p); shelves(p, 5)
    St = fig(p, 790, 1460, 0.9, look=-1, acc=("bun",), mouth="smile", arms=((-1.3, -1.6), (0.3, 0.2)))
    h = St["hands"][0]; p.rrect(h[0] - 14, h[1] - 50, h[0] + 14, h[1] + 10, 6, 4, INK, WHITE); p.dot((h[0], h[1] - 58), 7, GOLD)
    J = fig(p, 470, 1460, 0.8, look=1, eyes="bliss" if t > 0.9 else "dot", mouth="smile" if t > 1.2 else None, legs=(1.35, -1.35), arms=((-0.9, 0.3), (0.9, -0.3)))
    hc = J["hc"]
    if t > 0.35:
        rng = random.Random(2)
        for i in range(24):
            q = min(1, (t - 0.35) / 0.7) * rng.uniform(0.5, 1); p.dot((lerp(h[0] - 20, hc[0] + 40, q), lerp(h[1] - 60, hc[1], q) + rng.uniform(-30, 30) * q), 3, GOLD + (int(220 * (1 - q * 0.7)),))
        wisp(p, h[0] - 20, h[1] - 60, hc[0] + 20, hc[1] + 4, t, amp=16, w0=6, grow=ss((t - 0.4) / 0.6))
    if t > 1.2:
        for i in range(3):
            tt = t - 1.2 - i * 0.25
            if tt > 0: heart(p, hc[0] - 30 + i * 30, hc[1] - 70 - tt * 60, 10 * eob(tt / 0.3), GOLD + (int(255 * (1 - ss((tt - 0.8) / 0.4))),), 4)

def s_walkout(p, t, D):
    p.k = 1.0 + 0.05 * ss(t / D)
    ground(p)
    storefront(p, 40, 520, 1460, 900, door_open=1 - ss((t - 1.0) / 0.4))
    u = ss(t / 2.6); x = lerp(400, 640, u); ph = t * 9 * (1 if u < 1 else 0)
    wisp(p, x - 30, 1260, x - 380, 1280, t, amp=20, w0=9)
    fig(p, x, 1460, 0.9, look=1, mouth="smile", legs=(0.3 * math.sin(ph), -0.3 * math.sin(ph)), arms=((-0.3 * math.sin(ph), -0.3 * math.sin(ph)), (0.3 * math.sin(ph), 0.3 * math.sin(ph))))
    tt = 2 * BEAT
    for i, (bx, acc) in enumerate(((780, ("bun",)), (880, ("hat",)), (980, ("bob",)))):
        q = t - tt - i * 0.18
        turned = q > 0; hop = -14 * math.sin(math.pi * min(1, max(0, q) / 0.25)) if turned else 0
        fig(p, bx, 1460 + hop, 0.75, look=-1 if turned else 0.6, eyes="wide" if turned else "dot", acc=acc, dress=WHITE if "bun" in acc or "bob" in acc else None)

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.4)
    lg = L.spr("logo_gold.png", 220); l2 = lg.copy(); l2.putalpha(lg.getchannel("A").point(lambda v: int(v * u)))
    img.paste(l2, ((L.W - lg.width) // 2, 560), l2)
    u2 = ss((t - 0.3) / 0.4)
    d.text((L.W / 2, 900), "Survived 10,000 feet.", font=BOD(68), fill=INK + (int(255 * u2),), anchor="mm")
    d.text((L.W / 2, 990), "Came back for the scent.", font=BOD(68), fill=GOLDT + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.8) / 0.4)
    d.line([(L.W / 2 - 70, 1070), (L.W / 2 + 70, 1070)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((L.W / 2, 1140), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")
    d.text((L.W / 2, 1205), "O-17, Lajpat Nagar-II  ·  R Cube Monad Mall, Noida", font=MON(28, "Medium"), fill=LINE2 + (int(255 * u3),), anchor="mm")
    d.text((L.W / 2, 1265), "Physics demo. Please don’t jump out of planes.", font=MON(24, "Medium"), fill=LINE2 + (int(180 * u3),), anchor="mm")

PL = [
    ("jump", 5, [(0, "What happens if you jump from *10,000 feet* with no parachute…"), (3, "…and aim for a *bouncy castle?*")]),
    ("maths", 3, [(0, "Let’s do the maths.")]),
    ("terminal", 6, [(0, "In about 10 seconds, you hit terminal velocity:"), (3.5, "roughly *200 kilometres an hour.*")]),
    ("drag", 5, [(0, "Air resistance stops you getting faster."), (3, "It doesn’t stop *you.*")]),
    ("minute", 4, [(0, "From 10,000 feet, you fall for about *a minute.*")]),
    ("choices", 4, [(0, "Plenty of time to rethink *your choices.*")]),
    ("castle", 5, [(0, "Down below: a bouncy castle, held up by one *small fan.*")]),
    ("gforce", 6, [(0, "Stopping from that speed in one and a half metres of air…"), (3.5, "…is about *a hundred g.*")]),
    ("pilot", 4, [(0, "Fighter pilots black out at about *nine.*")]),
    ("pop", 4, [(0, "The castle bursts. *Physics wins.*")]),
    ("rewind", 6, [(0, "But this is the internet…"), (2, "…so let’s say it’s an *indestructible* bouncy castle.")]),
    ("tough", 3, [(0, "And he’s *indestructible* too.")]),
    ("throw", 4, [(0, "Now let’s throw him again…")]),
    ("land", 3, [(0, "…and finally see *what happens.*")]),
    ("energy", 5, [(0, "All that energy has nowhere to go…"), (3, "…except *back up.*")]),
    ("over", 6, [(0, "Right over Lajpat Nagar…"), (2.5, "…and through the door of *Mi Amor Paris.*")]),
    ("shelves", 5, [(0, "He landed between the shelves."), (2.5, "Not a single bottle *fell.*")]),
    ("smell", 4, [(0, "His first words? *“What’s that smell?”*")]),
    ("walkout", 5, [(0, "He walked out…"), (2, "…and the whole market *turned to look.*")]),
    ("promo", 5, [(0, "The store is real: *O-17, Lajpat Nagar-II.*"), (3, "No parachute needed.")]),
    ("bend2", 5, []),
]
L.setup(PL)
for (n, b, _), st in zip(PL, L.STARTS): S[n] = st * BEAT
L.CARDS["bend2"] = c_end
L.SCENES.update(jump=s_jump, maths=s_fall("maths"), terminal=s_fall("terminal"), drag=s_fall("drag"), minute=s_fall("minute"),
                choices=s_fall("choices"), castle=s_fall("castle"), gforce=s_fall("gforce"), pilot=s_fall("pilot"), pop=s_pop,
                rewind=s_rewind, tough=s_tough, throw=s_throw, land=s_land, energy=s_energy, over=s_over, shelves=s_shelves,
                smell=s_smell, walkout=s_walkout)
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-09-bouncy-castle/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        L.stills([float(x) for x in sys.argv[2:]], "b2")
    elif len(sys.argv) > 1 and sys.argv[1] == "mid":
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.15, 0.8)]
        L.stills(ts, "b2")
    else:
        L.run(L.OUT + "bounce_v2_silent.mp4")
