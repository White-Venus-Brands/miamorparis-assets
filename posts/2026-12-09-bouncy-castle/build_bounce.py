# "10,000 feet onto a bouncy castle": physics explainer -> Mi Amor Paris store gag (stick figures, 9 Dec 2026)
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
from story_extra import hat_at, SEMI

GRID = (214, 206, 190)
def grid(p, a=90):
    for x in range(60, 1030, 60): p.line([(x, 720), (x, 1560)], 2, GRID + (a,))
    for y in range(720, 1570, 60): p.line([(60, y), (1020, y)], 2, GRID + (a,))

def arrow(p, a, b, w=7, col=INK, head=26):
    p.line([a, b], w, col); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-1, 1):
        p.line([b, (b[0] - head * math.cos(ang + s * 0.45), b[1] - head * math.sin(ang + s * 0.45))], w, col)

def cloud(p, x, y, s=1.0, a=255):
    pts = []
    for i, (dx, r) in enumerate(((-70, 34), (-30, 48), (20, 56), (70, 40))):
        pts.append((x + dx * s, y - 10 * s, r * s))
    for (cx, cy, r) in pts: p.circle((cx, cy), r, 0, fill=WHITE + (a,))
    p.rrect(x - 105 * s, y - 10 * s, x + 110 * s, y + 30 * s, 20 * s, 0, None, WHITE + (a,))
    for (cx, cy, r) in pts:
        p.line([(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(math.pi * 1.05, math.pi * 1.95, 14)], 4, LINE2 + (int(a * 0.8),))
    p.line([(x - 105 * s, y + 30 * s), (x + 110 * s, y + 30 * s)], 4, LINE2 + (int(a * 0.8),))

def plane(p, x, y, s=1.0):
    body = [(x - 150 * s, y), (x + 120 * s, y - 6 * s), (x + 165 * s, y + 12 * s), (x + 120 * s, y + 30 * s), (x - 140 * s, y + 30 * s)]
    p.poly(body, fill=WHITE, col=INK, w=6)
    p.poly([(x - 150 * s, y + 2), (x - 175 * s, y - 60 * s), (x - 130 * s, y - 60 * s), (x - 100 * s, y)], fill=WHITE, col=INK, w=5)
    p.poly([(x - 10 * s, y + 20 * s), (x + 50 * s, y + 20 * s), (x - 40 * s, y + 90 * s), (x - 70 * s, y + 90 * s)], fill=WHITE, col=INK, w=5)
    for i in range(5): p.circle((x - 60 * s + i * 34 * s, y + 12 * s), 7 * s, 3, INK)
    p.rrect(x + 70 * s, y + 4 * s, x + 90 * s, y + 28 * s, 3, 3, INK, (40, 36, 32))

def dial(p, cx, cy, r, frac, label, value, unit, col=GOLD):
    p.line([(cx + r * math.cos(a), cy - r * math.sin(a)) for a in np.linspace(math.pi, 0, 40)], 8)
    for i in range(11):
        a = math.pi * (1 - i / 10); r0 = r - (22 if i % 5 == 0 else 12)
        p.line([(cx + r0 * math.cos(a), cy - r0 * math.sin(a)), (cx + r * math.cos(a), cy - r * math.sin(a))], 4)
    a = math.pi * (1 - min(1, frac)); p.line([(cx, cy), (cx + (r - 30) * math.cos(a), cy - (r - 30) * math.sin(a))], 8, col)
    p.dot((cx, cy), 12)
    p.text((cx, cy + 70), value, lambda s: MON(s, "Bold"), 74, INK)
    p.text((cx, cy + 130), unit, lambda s: MON(s, "Medium"), 34, LINE2)

def skydiver(p, x, y, s, t, face="dot"):
    w = 0.12 * math.sin(t * 9)
    return fig(p, x, y, s, look=0, eyes=face, legs=(0.55 + w, -0.55 - w), arms=((-2.2 - w, -2.5), (2.2 + w, 2.5)))

def castle(p, cx, base, s=1.0, squash=0.0, pop=0.0):
    k = 1 - 0.45 * squash; W_ = 300 * s * (1 + 0.15 * squash)
    if pop > 0:
        h = 70 * s * (1 - 0.4 * pop)
        pts = [(cx - W_, base)] + [(cx - W_ + i * 2 * W_ / 12, base - h - (18 if i % 2 else 0) * s) for i in range(13)] + [(cx + W_, base)]
        p.poly(pts, fill=(236, 214, 160), col=INK, w=6)
        for i in range(5): p.line([(cx - W_ + 80 + i * 110, base - 10), (cx - W_ + 120 + i * 110, base - h + 10)], 3, LINE2)
        return
    H = 260 * s * k; top = base - H
    p.rrect(cx - W_, top + 40 * s * k, cx + W_, base, 30 * s, 6, INK, (240, 220, 168))
    for i, tx in enumerate((cx - W_, cx - W_ / 3, cx + W_ / 3, cx + W_)):
        th = (H + 60 * s * k) if i in (0, 3) else H + 10 * s * k
        p.rrect(tx - 40 * s, base - th, tx + 40 * s, base, 30 * s, 6, INK, (250, 246, 236) if i % 2 else (196, 154, 78))
        p.dot((tx, base - th - 6), 16 * s, RED)
    p.line(p.bez((cx - 90 * s, base), (cx - 90 * s, base - 150 * s * k), (cx + 90 * s, base - 150 * s * k), (cx + 90 * s, base)), 6)
    p.rrect(cx - W_ - 20 * s, base - 70 * s * k, cx + W_ + 20 * s, base, 30 * s, 6, INK, (250, 246, 236))
    for i in range(7): p.line([(cx - W_ + 40 + i * (2 * W_ - 80) / 6, base - 64 * s * k), (cx - W_ + 40 + i * (2 * W_ - 80) / 6, base - 6)], 3, LINE2)

def fan(p, x, base, t):
    p.rrect(x - 60, base - 120, x + 60, base, 10, 6, INK, WHITE)
    c = (x, base - 60); p.circle(c, 44, 5, INK, fill=(236, 228, 212))
    for i in range(3):
        a = t * 14 + i * 2.094; p.line([c, (c[0] + 38 * math.cos(a), c[1] + 38 * math.sin(a))], 9, LINE2)
    p.dot(c, 8)

def jet(p, x, y, s=1.0):
    body = [(x - 180 * s, y + 10 * s), (x + 150 * s, y), (x + 200 * s, y + 12 * s), (x + 150 * s, y + 26 * s), (x - 180 * s, y + 30 * s)]
    p.poly(body, fill=WHITE, col=INK, w=6)
    p.poly([(x - 40 * s, y + 24 * s), (x + 60 * s, y + 24 * s), (x - 100 * s, y + 110 * s), (x - 150 * s, y + 110 * s)], fill=WHITE, col=INK, w=5)
    p.poly([(x - 170 * s, y + 10 * s), (x - 200 * s, y - 60 * s), (x - 150 * s, y - 60 * s), (x - 120 * s, y + 8 * s)], fill=WHITE, col=INK, w=5)
    p.line(p.bez((x + 40 * s, y + 2 * s), (x + 70 * s, y - 40 * s), (x + 120 * s, y - 20 * s), (x + 140 * s, y + 2 * s)), 5)
    p.circle((x + 85 * s, y - 12 * s), 14 * s, 4, INK, fill=PAPER)

def storefront(p, x0, x1, base, top, door_open=0.0):
    p.poly([(x0, base), (x0, top), (x1, top), (x1, base)], fill=(250, 246, 236), col=INK, w=6)
    p.rrect(x0 + 40, top + 26, x1 - 40, top + 118, 8, 0, None, INK)
    p.text(((x0 + x1) / 2, top + 72), "Mi Amor Paris", BOD, 56, GOLD)
    p.line(p.bez((x0 - 10, top + 140), (x0 + 200, top + 196), (x1 - 200, top + 196), (x1 + 10, top + 140)), 5)
    p.rrect(x0 + 40, top + 230, x0 + 280, base - 120, 6, 5, INK, (236, 228, 212))
    for i in range(3): bottle(p, x0 + 90 + i * 72, base - 130, 64, label=False, cap_col=GOLD, w=4)
    dx0, dx1 = x1 - 250, x1 - 60
    p.rrect(dx0, top + 220, dx1, base, 4, 6, INK, (226, 236, 236))
    if door_open > 0:
        p.poly([(dx0, top + 220), (dx0 + (dx1 - dx0) * (1 - door_open), top + 200), (dx0 + (dx1 - dx0) * (1 - door_open), base + 10), (dx0, base)], fill=(206, 222, 222), col=INK, w=5)
    p.dot((dx1 - 24, (top + base) / 2 + 40), 7)

def delhi_row(p, base, x_off=0):
    for i, (w_, h_) in enumerate(((150, 260), (120, 340), (180, 230), (130, 300), (160, 250), (140, 320), (170, 270))):
        x = 40 + i * 160 + x_off
        p.line([(x, base), (x, base - h_), (x + w_, base - h_), (x + w_, base)], 4, LINE2 + (170,))
        for r in range(2):
            for c in range(2): p.rrect(x + 26 + c * 60, base - h_ + 30 + r * 70, x + 56 + c * 60, base - h_ + 62 + r * 70, 3, 3, LINE2 + (150,), None)

# ---------------- scenes ----------------
def s_jump(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    cloud(p, 200, 1250, 1.1); cloud(p, 330, 760, 0.8)
    plane(p, 560 - 40 * t, 880, 1.15)
    u = ss((t - 0.5) / 1.4)
    if u > 0:
        J = skydiver(p, lerp(620, 600, u), lerp(1000, 1260, u), 0.75, t)
    T2 = 3 * BEAT
    if t > T2:
        a = ss((t - T2) / 0.5)
        castle(p, 820, 1540, 0.35); p.text((820, 1350), "?", BOD, 90 * a, GOLDT)

def s_maths(p, t, D):
    grid(p)
    u = ss(t / 0.8)
    p.text((540, 1060), "v² = 2ad", BODR, 150, INK + (int(255 * u),))
    p.line([(330, 1150), (330 + 420 * ss((t - 0.3) / 0.6), 1150)], 6, GOLD)

def s_terminal(p, t, D):
    grid(p, 60)
    for i in range(5):
        y = (1700 - ((t * 420 + i * 260) % 1100)); cloud(p, (190, 890)[i % 2] + (i * 37) % 60, y, 0.9, 210)
    skydiver(p, 540, 1460, 0.85, t)
    v = 200 * ss(t / (3.5 * BEAT))
    dial(p, 540, 940, 170, v / 240, "", f"{v:.0f}", "km/h")

def s_drag(p, t, D):
    grid(p, 60)
    J = skydiver(p, 540, 1380, 0.85, t)
    hc = J["hc"]; u = ss(t / 0.6)
    arrow(p, (540, 1340), (540, 1340 + 190 * u), 9, INK); p.text((640, 1480), "gravity", BOD, 40, INK, anchor="lm")
    arrow(p, (540, hc[1] - 60), (540, hc[1] - 60 - 190 * u), 9, GOLD); p.text((640, hc[1] - 160), "air", BOD, 40, GOLDT, anchor="lm")
    if t > 3 * BEAT:
        a = ss((t - 3 * BEAT) / 0.4); p.text((540, 820), "= still falling", BOD, 56, INK + (int(255 * a),))

def s_minute(p, t, D):
    p.k = 1.0
    delhi_row(p, 1500)
    for i in range(3): cloud(p, 200 + i * 320, 900 - ((t * 120 + i * 150) % 300) + 150, 0.6, 180)
    skydiver(p, 540, 1080 + 40 * t, 0.5, t)
    secs = min(60, int(t / D * 60) + 1)
    p.rrect(330, 1220, 750, 1350, 20, 6, INK, WHITE); p.text((540, 1286), f"0:{secs:02d}", lambda s: MON(s, "Bold"), 80, INK)

def s_castle(p, t, D):
    p.k = 1.0 + 0.05 * t / D
    ground(p); castle(p, 560, 1460, 1.0)
    fan(p, 160, 1460, t); p.line(p.bez((220, 1420), (260, 1440), (300, 1430), (330, 1420)), 10, LINE2)
    if t > 1.0:
        a = ss((t - 1.0) / 0.4); arrow(p, (160, 1280), (160, 1360), 5, GOLD); p.text((160, 1250), "one small fan", BOD, 40, GOLDT + (int(255 * a),))

def s_gforce(p, t, D):
    grid(p, 60)
    u = ss((t - 0.2) / 1.0)
    p.text((540, 800), "200 km/h  →  0", lambda s: MON(s, "Bold"), 58, INK + (int(255 * u),))
    p.text((540, 870), "in 1.5 m of air", BOD, 46, LINE2 + (int(255 * u),))
    g = 100 * ss((t - 3.5 * BEAT + 0.6) / 0.9)
    dial(p, 540, 1270, 190, g / 110, "", f"{g:.0f} g", "")

def s_pilot(p, t, D):
    grid(p, 60)
    jet(p, 520 + 30 * math.sin(t), 1060, 1.3)
    p.rrect(330, 1260, 750, 1380, 20, 6, INK, WHITE); p.text((540, 1320), "9 g", lambda s: MON(s, "Bold"), 76, INK)
    p.text((540, 1430), "pilots black out", BOD, 44, LINE2)

def s_pop(p, t, D, rev=False):
    p.k = 1.0
    ground(p)
    tp = 0.5
    pop = ss((t - tp) / 0.35)
    if rev: pop = 1 - ss(t / 0.8)
    castle(p, 560, 1460, 1.0, pop=pop) if pop > 0.02 else castle(p, 560, 1460, 1.0)
    if 0.02 < pop < 0.99 and not rev:
        for i in range(10):
            a = i * 0.63; r = 120 + 260 * pop; p.line([(560 + r * 0.7 * math.cos(a), 1300 + r * 0.5 * math.sin(a)), (560 + r * math.cos(a), 1300 + r * 0.7 * math.sin(a))], 5, LINE2 + (int(255 * (1 - pop)),))
    if pop > 0.6 and not rev: p.text((560, 1080), "POP.", lambda s: MON(s, "ExtraBold"), 110, RED)
    if rev:
        for i in range(6): p.line([(60, 760 + i * 140 + 30 * math.sin(t * 30 + i)), (1020, 760 + i * 140 + 30 * math.sin(t * 30 + i))], 3, LINE2 + (60,))
        p.text((540, 900), "◀◀", MON, 120, INK + (int(255 * (1 - ss((t - 1.2) / 0.4))),))

def s_rewind(p, t, D): s_pop(p, t, D, rev=True)

def s_bounce(p, t, D):
    p.k = 1.0
    delhi_row(p, 1460, -40)
    ground(p, 1460, 40, 1040)
    tl = 0.45
    sq = math.exp(-((t - tl) / 0.12) ** 2) if t > 0.1 else 0
    castle(p, 260, 1460, 0.55, squash=sq)
    if t < tl:
        skydiver(p, 260, lerp(700, 1300, t / tl), 0.6, t)
    else:
        u = (t - tl) / (D - tl); x = lerp(260, 1150, u); y = 1330 - 1300 * u * (1 - u) * 1.9
        pts = [(lerp(260, 1150, q), 1330 - 1300 * q * (1 - q) * 1.9) for q in np.linspace(0, u, 30)]
        p.line(pts, 6, GOLD + (200,))
        fig(p, x, y + 150, 0.6, look=1, lean=t * 7, legs=(0.6 * math.sin(t * 9), -0.6), arms=((-2.4, -2.8), (2.4, 2.8)), eyes="wide", mouth="o")
    if t < tl + 0.6 and t > tl:
        p.text((260, 1080), "BOING", lambda s: MON(s, "ExtraBold"), 90, GOLDT)
    p.rrect(700, 1160, 1000, 1220, 8, 4, INK, WHITE); p.text((850, 1190), "LAJPAT NAGAR", lambda s: MON(s, "Bold"), 30, INK)

def s_store(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    storefront(p, 120, 960, 1460, 840, door_open=ss((t - 1.2) / 0.2))
    u = ss(t / 1.3); x = lerp(-120, 860, u); y = lerp(900, 1330, u)
    if t < 1.5: fig(p, x, y, 0.6, look=1, lean=t * 6 + 1.0, legs=(0.6, -0.6), arms=((-2.4, -2.8), (2.4, 2.8)), eyes="wide", mouth="o")

def s_smell(p, t, D):
    p.k = 1.0 + 0.05 * t / D
    ground(p)
    for yy in (900, 1060):
        p.line([(120, yy), (560, yy)], 5, LINE2)
        for i in range(6): bottle(p, 150 + i * 70, yy, 58 + (i % 2) * 14, label=False, cap_col=GOLD if i % 2 else INK, w=4)
    fig(p, 820, 1460, 0.9, look=-1, acc=("bun",), mouth="smile", arms=((-0.6, -1.0), (0.3, 0.2)))
    p.rrect(620, 1250, 1000, 1460, 6, 7, INK, (236, 228, 212)); p.line([(600, 1250), (1020, 1250)], 9)
    J = fig(p, 380, 1460, 0.9, look=1, eyes="bliss" if t > 0.8 else "wide", legs=(1.3, 0.9), lean=-0.1, arms=((-0.6, 0.4), (0.7, 0.4)))
    hc = J["hc"]
    for i in range(3):
        a = t * 3 + i * 2.1; p.dot((hc[0] + 50 * math.cos(a), hc[1] - 50 + 14 * math.sin(a)), 7, GOLD)
    wisp(p, 260, 1000, hc[0] - 10, hc[1] + 6, t, amp=18, w0=6, grow=ss(t / 0.8))

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.4)
    lg = L.spr("logo_gold.png", 220); l2 = lg.copy(); l2.putalpha(lg.getchannel("A").point(lambda v: int(v * u)))
    img.paste(l2, ((L.W - lg.width) // 2, 600), l2)
    u2 = ss((t - 0.3) / 0.4)
    d.text((L.W / 2, 930), "Don’t try the jump.", font=BOD(70), fill=INK + (int(255 * u2),), anchor="mm")
    d.text((L.W / 2, 1020), "Try the scents.", font=BOD(70), fill=GOLDT + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.8) / 0.4)
    d.line([(L.W / 2 - 70, 1100), (L.W / 2 + 70, 1100)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((L.W / 2, 1170), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")
    d.text((L.W / 2, 1240), "Physics demo. Please don’t jump out of planes.", font=MON(26, "Medium"), fill=LINE2 + (int(200 * u3),), anchor="mm")

L.CARDS["bend"] = c_end
L.SCENES.update(jump=s_jump, maths=s_maths, terminal=s_terminal, drag=s_drag, minute=s_minute, castle=s_castle, gforce=s_gforce,
                pilot=s_pilot, pop=s_pop, rewind=s_rewind, bounce=s_bounce, store=s_store, smell=s_smell)
PLB = [
    ("jump", 5, [(0, "What happens if you jump from *10,000 feet* with no parachute…"), (3, "…and aim for a *bouncy castle?*")]),
    ("maths", 3, [(0, "Let’s do the maths.")]),
    ("terminal", 6, [(0, "In about 10 seconds, you hit terminal velocity:"), (3.5, "roughly *200 kilometres an hour.*")]),
    ("drag", 5, [(0, "Air resistance stops you getting faster."), (3, "It doesn’t stop *you.*")]),
    ("minute", 4, [(0, "From 10,000 feet, you fall for about *a minute.*")]),
    ("castle", 5, [(0, "A bouncy castle is held up by one *small fan.*")]),
    ("gforce", 6, [(0, "Stopping from that speed in one and a half metres of air…"), (3.5, "…is about *a hundred g.*")]),
    ("pilot", 4, [(0, "Fighter pilots black out at about *nine.*")]),
    ("pop", 4, [(0, "The castle bursts. *Physics wins.*")]),
    ("rewind", 4, [(0, "But this is the internet…"), (2, "…so let’s *watch anyway.*")]),
    ("bounce", 6, [(0, "*Boing!* He bounced right over Lajpat Nagar…")]),
    ("store", 5, [(0, "…and straight through the door of *Mi Amor Paris.*")]),
    ("smell", 4, [(0, "His first words? *“What’s that smell?”*")]),
    ("promo", 5, [(0, "The store is real: *O-17, Lajpat Nagar-II.*"), (3, "No parachute needed.")]),
    ("bend", 5, []),
]
L.setup(PLB)
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-09-bouncy-castle/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        L.stills([float(x) for x in sys.argv[2:]], "bc")
    else:
        L.run(L.OUT + "bounce_silent.mp4")
