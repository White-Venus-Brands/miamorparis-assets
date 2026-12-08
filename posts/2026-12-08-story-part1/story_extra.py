# Extra scenes for The Banned Perfume Parts 2 and 3 (uses story_lib drawing kit)
import math, random
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import (Pen, INK, GOLD, GOLDT, WHITE, PAPER, LINE2, RED, BEAT, SS, W, H, MON, BOD, BODR,
                       ss, lerp, eob, wisp, sparkle, heart, bottle, ground, fig, bust, eiffel, lamppost, moon, STAMP)

SEMI = lambda s: MON(s, "SemiBold")

def glasses(p, J, look, s=1.0):
    hc, R = J["hc"], J["R"]; lk = max(-1, min(1, look)); ex = hc[0] + lk * R * 0.42; sep = R * 0.36 * (1 - 0.5 * abs(lk)); ey = hc[1] - R * 0.08
    for e in (-1, 1): p.circle((ex + e * sep, ey), 10 * s, 3 * s, INK)
    p.line([(ex - sep + 10 * s, ey), (ex + sep - 10 * s, ey)], 3 * s)

def stache(p, J, look, s=1.0):
    hc, R = J["hc"], J["R"]; lk = max(-1, min(1, look)); mx = hc[0] + lk * R * 0.42; my = hc[1] + R * 0.3
    p.line(p.bez((mx - 16 * s, my + 4 * s), (mx - 8 * s, my - 6 * s), (mx, my - 1 * s)), 6 * s)
    p.line(p.bez((mx, my - 1 * s), (mx + 8 * s, my - 6 * s), (mx + 16 * s, my + 4 * s)), 6 * s)

def hat_at(p, x, y, R=34):
    dome = [(x + R * 0.78 * math.cos(a), y - R * 0.85 * math.sin(a)) for a in np.linspace(0, math.pi, 20)]
    p.poly(dome, fill=INK, col=INK, w=4); p.line([(x - R * 1.25, y), (x + R * 1.25, y)], 8)

def stamp_at(img, x, y, sc, a=0.9):
    st = STAMP.resize((int(STAMP.width * sc * SS), int(STAMP.height * sc * SS)), Image.BICUBIC)
    st.putalpha(st.getchannel("A").point(lambda v: int(v * a))); img.paste(st, (int(x * SS - st.width / 2), int(y * SS - st.height / 2)), st)

# ---------------- phone chat ----------------
def wrap(txt, f, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (8, 8))); words = txt.split(" "); lines = []; cur = ""
    for w in words:
        tst = (cur + " " + w).strip()
        if d.textlength(tst, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = tst
    if cur: lines.append(cur)
    return lines, [d.textlength(l, font=f) for l in lines]

def phone_chat(p, t, D, title, sub, msgs, push=0.07, avatar="?"):
    p.cx, p.cy = 540, 1100; p.k = 1.0 + push * ss(t / D)
    x0, x1, y0, y1 = 250, 830, 560, 1640
    p.rrect(x0, y0, x1, y1, 70, 14, INK, (250, 247, 240)); p.rrect(470, y0 + 26, 610, y0 + 60, 18, 0, None, INK)
    p.line([(x0 + 8, y0 + 190), (x1 - 8, y0 + 190)], 3, LINE2 + (90,))
    p.circle((350, y0 + 132), 36, 0, fill=(200, 194, 184)); p.text((350, y0 + 132), avatar, MON, 34 if len(avatar) > 1 else 40, WHITE)
    p.text((405, y0 + 118), title, SEMI, 34, INK, anchor="lm"); p.text((405, y0 + 158), sub, MON, 24, LINE2, anchor="lm")
    fs = 34; f = SEMI(fs); y = y0 + 230
    for m in msgs:
        ta, txt, side = m[0], m[1], m[2]; name = m[3] if len(m) > 3 else None
        lines, ws = wrap(txt, f, 360); bh = 34 + len(lines) * 44 + (34 if name else 0); bw = max(ws + [SEMI(24).getlength(name) if name else 0]) + 56
        if t < ta:
            if side == "l" and t > ta - 0.7:
                p.rrect(x0 + 40, y, x0 + 180, y + 74, 37, 0, None, (226, 220, 208))
                for i in range(3):
                    a = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 10 - i * 0.9)); p.dot((x0 + 76 + i * 34, y + 37), 8, LINE2 + (int(255 * a),))
            break
        u = eob((t - ta) / 0.25)
        bx = x0 + 40 if side == "l" else x1 - 40 - bw
        col = (226, 220, 208) if side == "l" else (234, 214, 170)
        cx0 = bx if side == "l" else bx + bw * (1 - u)
        p.rrect(cx0, y, cx0 + bw * u, y + bh, 32, 0, None, col)
        if u > 0.85:
            yy = y + 30
            if name: p.text((bx + 28, yy), name, lambda s: MON(s, "SemiBold"), 22, GOLDT, anchor="lm"); yy += 34
            for i, l in enumerate(lines): p.text((bx + 28, yy + 10 + i * 44), l, SEMI, fs, INK, anchor="lm")
        y += bh + 22
    p.rrect(x0 + 40, y1 - 120, x1 - 40, y1 - 60, 30, 3, LINE2 + (120,), None)

# ---------------- places ----------------
def gate_scene(p, t, D, man=True, riya="window", hat="on", push=0.05, theo_pose=None, riya_pose=None, envelope=None):
    p.k = 1.0 + push * ss(t / D)
    ground(p); moon(p, 900, 820, 48)
    rng = random.Random(5)
    for i in range(10):
        x, y = rng.uniform(420, 1000), rng.uniform(760, 980); a = 0.5 + 0.5 * math.sin(t * 3 + i)
        if abs(x - 900) > 80 or abs(y - 820) > 80: p.dot((x, y), 3 + 1.4 * a, LINE2 + (int(110 + 100 * a),))
    # house + window
    p.poly([(60, 1460), (60, 760), (400, 760), (400, 1460)], fill=(232, 224, 208), col=LINE2, w=5)
    p.rrect(130, 830, 330, 1010, 6, 5, INK, (255, 238, 196))
    J = None
    if riya == "window":
        J = fig(p, 230, 1085, 0.62, look=1, acc=("pony",), eyes="wide" if t > 0.4 else "dot")
        p.rrect(130, 830, 330, 1010, 6, 5, INK, None); p.line([(230, 830), (230, 1010)], 4)
        p.poly([(124, 1012), (336, 1012), (336, 1150), (124, 1150)], fill=(232, 224, 208), w=0); p.line([(110, 1012), (350, 1012)], 7)
    lamppost(p, 960, 1460, 420, glow=1.0)
    # gate
    gx0, gx1 = 400, 760
    for x in np.arange(gx0 + 20, gx1, 34):
        p.line([(x, 1460), (x, 1190)], 4, INK); p.poly([(x - 8, 1194), (x + 8, 1194), (x, 1172)], fill=INK, w=0)
    p.line([(gx0, 1230), (gx1, 1230)], 5); p.line([(gx0, 1410), (gx1, 1410)], 5)
    p.rrect(gx1, 1140, gx1 + 50, 1460, 4, 5, INK, WHITE); p.rrect(gx1 - 6, 1120, gx1 + 56, 1142, 4, 4, INK, WHITE)
    R_ = None
    if riya == "gate":
        rp = riya_pose or {}
        R_ = fig(p, 560, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, **rp)
        for x in np.arange(gx0 + 20, gx1, 34): p.line([(x, 1460), (x, 1190)], 4, INK)
        p.line([(gx0, 1230), (gx1, 1230)], 5); p.line([(gx0, 1410), (gx1, 1410)], 5)
    T_ = None
    if man:
        tp = theo_pose or {}
        T_ = fig(p, 860, 1460, 1.0, look=-1, acc=("hat",) if hat == "on" else (), **tp)
        if hat == "hand":
            h = T_["hands"][1]; hat_at(p, h[0] + 4, h[1] + 4, 30)
    return J, R_, T_

def balconies(p, t, D, push=0.05):
    p.k = 1.0 + push * ss(t / D)
    moon(p, 540, 800, 44)
    p.line([(60, 1500), (60, 880), (1020, 880), (1020, 1500)], 5, LINE2); p.line([(540, 880), (540, 1500)], 5, LINE2)
    for x0 in (120, 600): p.rrect(x0 + 130, 940, x0 + 290, 1300, 6, 5, LINE2, (236, 228, 212))

def railing(p):
    for (a, b) in ((90, 520), (560, 990)):
        p.rrect(a, 1300, b, 1330, 3, 5, INK, WHITE); p.line([(a, 1180), (b, 1180)], 7)
        for x in np.arange(a + 15, b, 30): p.line([(x, 1182), (x, 1300)], 4)

def letter(p, lines, t, t0=0.0, sz=50, extra=None, push=0.05, D=1):
    p.k = 1.0 + push * ss(t / D)
    p.rrect(180, 740, 900, 1470, 10, 5, INK, WHITE)
    p.line([(180, 740), (900, 740)], 3, GOLD)
    y = 840; n = 0
    for (txt, col, size) in lines:
        words = txt.split(" "); x = 250
        f = BOD(size)
        for w in words:
            ta = t0 + n * 0.16; n += 1
            if t >= ta:
                a = ss((t - ta) / 0.2)
                p.text((x, y), w, BOD, size, col + (int(255 * a),), anchor="lm")
            x += f.getlength(w + " ")
        y += size * 1.45
    if extra: extra(p, t)

def ship(p, x, y, s, t, who=True):
    bob = 4 * math.sin(t * 3)
    hull = [(x - 120 * s, y - 40 * s + bob), (x + 140 * s, y - 40 * s + bob), (x + 100 * s, y + 20 * s + bob), (x - 90 * s, y + 20 * s + bob)]
    p.poly(hull, fill=WHITE, col=INK, w=6 * s)
    p.line([(x, y - 40 * s + bob), (x, y - 260 * s + bob)], 6 * s)
    p.poly([(x + 8 * s, y - 250 * s + bob), (x + 8 * s, y - 70 * s + bob), (x + 120 * s, y - 70 * s + bob)], fill=(250, 246, 236), col=INK, w=5 * s)
    p.poly([(x - 8 * s, y - 220 * s + bob), (x - 8 * s, y - 70 * s + bob), (x - 90 * s, y - 70 * s + bob)], fill=(250, 246, 236), col=INK, w=5 * s)
    if who:
        hc = (x - 60 * s, y - 75 * s + bob); p.circle(hc, 12 * s, 4 * s, INK, fill=PAPER); p.dot((hc[0] - 10 * s, hc[1] - 8 * s), 5 * s)
        p.line([(hc[0], hc[1] + 12 * s), (hc[0], y - 40 * s + bob)], 4 * s)

def waves(p, y, t, x0=60, x1=1020, col=LINE2):
    for r in range(3):
        yy = y + r * 36; pts = [(x, yy + 7 * math.sin(x / 38 + t * 2.4 + r)) for x in np.arange(x0, x1 + 1, 12)]
        p.line(pts, 4, col + (200 - r * 50,))

def palm(p, x, base, s=1.0, t=0):
    top = (x + 30 * s, base - 170 * s); p.line(p.bez((x, base), (x + 6 * s, base - 90 * s), top), 7 * s)
    for i, a in enumerate((-2.6, -1.9, -1.2, -0.5, 0.2)):
        a2 = a + 0.05 * math.sin(t * 2 + i); e = (top[0] + 80 * s * math.cos(a2), top[1] + 80 * s * math.sin(a2) + 40 * s)
        p.line(p.bez(top, (top[0] + 60 * s * math.cos(a2), top[1] + 60 * s * math.sin(a2) - 10 * s), e), 6 * s)

def mapscene(p, t, D, route_u, ship_on=True, figs=False, fade_line=0.0, pulse_t=None):
    p.k = 1.0 + 0.04 * ss(t / D)
    A = (250, 920); B = (800, 1360)
    eiffel(p, A[0] - 10, A[1] - 30, 150); palm(p, B[0] + 40, B[1] - 20, 0.8, t)
    pts = p.bez(A, (900, 820), (180, 1420), B, n=60)
    n = int(len(pts) * route_u)
    a = int(255 * (1 - fade_line))
    for i in range(0, n - 1, 2): p.line([pts[i], pts[i + 1]], 4, GOLD + (a,))
    for c in (A, B): p.dot(c, 10, INK)
    p.text((A[0] + 10, A[1] + 50), "Paris", BOD, 44, INK); p.text((B[0] - 30, B[1] + 50), "Pondicherry", BOD, 44, INK)
    if ship_on and 0 < route_u < 1 and n > 1:
        q = pts[min(n - 1, len(pts) - 1)]; ship(p, q[0], q[1] - 10, 0.3, t, who=False)
    if pulse_t is not None and t > pulse_t:
        u = (t - pulse_t) % 1.2 / 1.2; p.circle(B, 10 + 40 * u, 4, GOLD + (int(255 * (1 - u)),))
    if figs:
        fig(p, A[0] + 130, A[1] + 120, 0.4, look=1, acc=("hat",)); fig(p, B[0] - 160, B[1] - 20, 0.4, look=-1, acc=("bun",), dress=WHITE)

def tree(p, t, D):
    p.k = 1.0 + 0.03 * ss(t / D)
    rows = [("Élise", ("bun",)), ("her daughter", ("bob",)), ("Nani", ("bun",)), ("Mum", ("bob",)), ("Riya", ())]
    for i, (lab, acc) in enumerate(rows):
        y = 790 + i * 165; u = ss((t - i * 0.28) / 0.3)
        if u <= 0: continue
        if i > 0:
            g = ss((t - i * 0.28 + 0.15) / 0.3); p.line([(430, y - 165 + 66), (430, y - 165 + 66 + 62 * g)], 5, GOLD)
        hc = bust(p, 430, y, 0.85 * u, 0.5, acc=acc)
        if i == 2: glasses(p, {"hc": hc, "R": 30 * 0.85 * u}, 0.5, 0.8)
        if i == 4:
            b = (hc[0] - 0.85 * 25.5, hc[1] - 0.45 * 25.5); p.line(p.bez(b, (b[0] - 30, b[1] - 8), (b[0] - 27, b[1] + 34)), 9)
        p.text((530, y - 14), lab, BOD, 46, (GOLDT if i in (0, 4) else INK) + (int(255 * u),), anchor="lm")
