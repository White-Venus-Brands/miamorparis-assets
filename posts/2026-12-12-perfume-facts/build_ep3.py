# Perfume Facts Ep 3: why the same perfume smells different on you (playbook build), 14 Dec 2026
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
import sketch
from build_riya import eout, cam
from build_all import poof
import pf_common as PC

DULL = (150, 146, 138); SUN = (232, 170, 60)

def friends(p, t, swap=0.0, mine_dull=False, hearts=True):
    ground(p)
    A = fig(p, 330, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, eyes="bliss", mouth="smile")
    B = fig(p, 750, 1460, 1.0, look=-1, acc=("bun",), eyes="dot" if not mine_dull else "dot", mouth=None)
    for i in range(3):
        wisp(p, 330, 1230, 250 + i * 80, 980, t, amp=20, w0=8, grow=1, phase=i)
    if hearts:
        q = (t % 1.4) / 1.4; heart(p, 330 + 40 * math.sin(t * 2), 960 - 80 * q, 20, RED + (int(255 * (1 - q)),), 4)
    if mine_dull:
        for i in range(3):
            wisp(p, 750, 1230, 700 + i * 50, 1060, t, amp=10, w0=6, col=DULL, grow=1, phase=i)
    return A, B

def s_hook(p, t, D):
    cam(p, 1.1)
    t2 = 2.5 * BEAT
    if t < t2:
        A, B = friends(p, t)
        h = B["hands"][1] if False else (690, 1250)
        u = eout(min(1, t / 0.5))
        bottle(p, lerp(400, 690, u), 1300, 80, label=False, cap_col=GOLD)
        p.text((520, 880), "(borrowed)", BOD, 44, LINE2 + (int(255 * ss((t - 0.6) / 0.3)),))
    else:
        tt = t - t2
        friends(p, t, mine_dull=True)
        p.text((750, 960), "??", lambda s: MON(s, "ExtraBold"), 80 * eob(min(1, tt / 0.3)), INK)

def raincloud(p, x, y, t, u):
    if u <= 0: return
    for dx, r in ((-50, 46), (0, 62), (55, 44)): p.circle((x + dx, y), r * u, 5, INK, fill=(210, 210, 214))
    for i in range(5):
        q = (t * 1.6 + i / 5) % 1
        p.line([(x - 60 + i * 30, y + 50 + 120 * q), (x - 66 + i * 30, y + 72 + 120 * q)], 4, (120, 150, 200, int(255 * (1 - q) * u)))

def s_doubt(p, t, D):
    cam(p, 1.25); ground(p)
    fig(p, 600, 1460, 1.0, look=-0.3, acc=("bun",), eyes="dot", arms=((-0.2, -0.1), (0.2, 0.1)), lean=0.08)
    raincloud(p, 600, 1000, t, ss(t / 0.5))

def s_myth(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    # pH meter
    cx, cy = 540, 1200
    p.poly([(cx + 260 * math.cos(a), cy - 260 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(cx - 260, cy)], fill=WHITE, col=INK, w=7)
    cols = [(200, 80, 70), (230, 160, 70), (230, 210, 90), (130, 180, 100), (80, 130, 190)]
    for i, c in enumerate(cols):
        a0, a1 = math.pi - i * math.pi / 5, math.pi - (i + 1) * math.pi / 5
        pts = [(cx + 230 * math.cos(a), cy - 230 * math.sin(a)) for a in np.linspace(a0, a1, 8)] + [(cx + 170 * math.cos(a), cy - 170 * math.sin(a)) for a in np.linspace(a1, a0, 8)]
        p.poly(pts, fill=c, w=0)
    ang = math.pi * (0.62 + 0.18 * math.sin(t * 5) * (1 if t < t2 else 0.2))
    p.line([(cx, cy), (cx + 200 * math.cos(ang), cy - 200 * math.sin(ang))], 9)
    p.dot((cx, cy), 18)
    p.text((cx, cy + 80), "pH", BOD, 80, INK)
    if t >= t2:
        tt = t - t2; sc = lerp(1.7, 1.0, ss(tt / 0.15))
        if tt > 0:
            f = lambda s: MON(s, "ExtraBold")
            p.rrect(cx - 220 * sc, 900 - 70 * sc, cx + 220 * sc, 900 + 70 * sc, 16, 9, RED, (255, 255, 255, 60))
            p.text((cx, 900), "MYTH?", f, 96 * sc, RED)

def pyramid(p, cx, by, t, lit, fly=0.0):
    rows = [("TOP", (244, 226, 170)), ("HEART", (236, 196, 180)), ("BASE", (200, 168, 130))]
    H = 170
    for i, (lab, col) in enumerate(rows):
        y1 = by - (2 - i) * H; y0 = y1 - H
        w0 = 90 + (2 - i) * 0 + i * 150; w1 = 90 + (i + 1) * 150
        dy = -fly * 300 if i == 0 else 0; a = int(255 * (1 - fly)) if i == 0 else 255
        on = lit == i
        p.poly([(cx - w0, y0 + dy), (cx + w0, y0 + dy), (cx + w1, y1 + dy), (cx - w1, y1 + dy)], fill=col + (a if on else int(a * 0.45),), col=INK + (a,), w=6)
        p.text((cx, (y0 + y1) / 2 + dy), lab, lambda s: MON(s, "ExtraBold"), 40, INK + (a,))

def clock(p, x, y, t, r=80, spin=4):
    p.circle((x, y), r, 6, INK, fill=WHITE)
    a = t * spin; p.line([(x, y), (x + r * 0.75 * math.sin(a), y - r * 0.75 * math.cos(a))], 6)
    p.line([(x, y), (x + r * 0.45 * math.sin(a / 12), y - r * 0.45 * math.cos(a / 12))], 8)

def s_time(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 3 * BEAT
    fig(p, 300, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, eyes="bliss", mouth="smile")
    fig(p, 780, 1460, 1.0, look=-1, acc=("bun",), eyes="dot")
    clock(p, 300, 900, t, 70, 9 if t > t2 else 3)
    clock(p, 780, 900, 0.0, 70, 0)
    if t > t2:
        u = ss((t - t2) / 0.3)
        p.text((300, 1010), "hour 3", lambda s: MON(s, "Bold"), 34, INK + (int(255 * u),))
        p.text((780, 1010), "minute 1", lambda s: MON(s, "Bold"), 34, RED + (int(255 * u),))

def s_pyr(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    lit = 0 if t < t2 else 2
    fly = 0 if t < t2 else ss((t - t2) / 0.8)
    pyramid(p, 540, 1520, t, lit, fly)
    if t < t2:
        for i in range(3): wisp(p, 500 + i * 40, 980, 460 + i * 60, 760, t, amp=14, w0=6, grow=1, phase=i)

def s_heat(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 2.5 * BEAT
    p.circle((820, 880), 80, 7, INK, fill=SUN)
    for i in range(10):
        a = i * 0.628 + t * 0.4
        p.line([(820 + 105 * math.cos(a), 880 + 105 * math.sin(a)), (820 + 140 * math.cos(a), 880 + 140 * math.sin(a))], 6, SUN)
    # thermometer
    p.rrect(150, 920, 210, 1300, 30, 6, INK, WHITE); p.circle((180, 1330), 48, 6, INK, fill=RED)
    lvl = lerp(1220, 960, ss(t / 1.2)); p.rrect(165, lvl, 195, 1310, 14, 0, None, RED)
    p.text((300, 960), "40°C", lambda s: MON(s, "ExtraBold"), 44 * ss(t / 0.6), RED)
    fig(p, 560, 1460, 1.0, look=0.4, acc=("pony",), dress=WHITE, eyes="dot", mouth="o" if t > t2 else None)
    sp = 2.2 if t > t2 else 1.0
    for i in range(5):
        q = (t * 0.6 * sp + i / 5) % 1
        y = 1200 - 520 * q
        p.line([(540 + i * 12 + 18 * math.sin(q * 10 + i), y + k * 14) for k in range(6)], 5, GOLD + (int(255 * (1 - q)),))

def arm(p, x, y, dry, t):
    p.rrect(x - 80, y - 360, x + 80, y + 40, 70, 7, INK, (236, 214, 190))
    if dry:
        for i in range(6):
            yy = y - 300 + i * 55; p.line([(x - 40, yy), (x - 10, yy + 12), (x + 14, yy - 4), (x + 40, yy + 8)], 3, (170, 140, 110))
    else:
        for i in range(4):
            sparkle(p, x - 40 + (i % 2) * 70, y - 280 + i * 80, 14 + 4 * math.sin(t * 4 + i), WHITE, 255, 4)

def s_skin(p, t, D):
    p.k = 1.0
    t2 = 3 * BEAT
    arm(p, 330, 1380, True, t); arm(p, 750, 1380, False, t)
    p.text((330, 1480), "dry", BOD, 52, INK); p.text((750, 1480), "moisturised", BOD, 52, INK)
    fade = 1.0 if t < t2 else max(0.15, 1 - (t - t2) / 1.2)
    for i in range(3):
        wisp(p, 330 - 30 + i * 30, 1020, 300 + i * 30, 760, t, amp=16, w0=7, grow=1, alpha=fade, phase=i)
        wisp(p, 750 - 30 + i * 30, 1020, 720 + i * 30, 720, t, amp=18, w0=8, grow=1, phase=i + 2)

def fingerprint(p, cx, cy, s, t, col=INK, grow=1.0):
    n = max(1, int(9 * grow))
    for k in range(n):
        r = (20 + k * 18) * s
        pts = [(cx + r * math.cos(a) * 0.8, cy + r * math.sin(a) + 6 * math.sin(a * 3 + k)) for a in np.linspace(0.3 + 0.1 * k, 2 * math.pi - 0.2, 40)]
        p.line(pts, 4, col)

def s_print(p, t, D):
    p.k = 1.0
    t2 = 3 * BEAT
    fingerprint(p, 540, 1150, 1.6, t, INK, ss(t / 1.0))
    if t >= t2:
        u = ss((t - t2) / 0.8)
        for i in range(6):
            a = i * 1.047 + t * 0.5
            wisp(p, 540, 1150, 540 + 330 * math.cos(a), 1150 + 330 * math.sin(a), t, amp=26, w0=9, grow=u, phase=i)
        p.text((540, 1540), "+ your perfume", BOD, 56, GOLDT + (int(255 * u),))

def s_twist(p, t, D):
    cam(p, 1.15)
    t2 = 2 * BEAT
    friends(p, t, mine_dull=False, hearts=False)
    if t > t2:
        u = ss((t - t2) / 0.4)
        bottle(p, 890, 1440, 110 * eob(min(1, (t - t2) / 0.4)) + 1, label=True, cap_col=GOLD)
        for i in range(4): sparkle(p, 830 + i * 40, 1230 - 20 * (i % 2), 16 * u, GOLD)
        for i in range(3): wisp(p, 750, 1230, 700 + i * 50, 980, t, amp=18, w0=8, grow=u, phase=i)

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    d.text((W / 2, 760), "PERFUME FACTS", font=MON(80, "ExtraBold"), fill=INK + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.3) / 0.35)
    d.text((W / 2, 860), "Next: why perfume lasts longer on your clothes", font=BOD(42), fill=LINE2 + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.7) / 0.35)
    d.line([(W / 2 - 70, 940), (W / 2 + 70, 940)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1010), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")

PL = [
    ("hook", 5, [(0, "Your friend’s perfume smells *amazing* on her."), (2.5, "On you? It smells… *different.*")]),
    ("doubt", 3, [(0, "And you start wondering if it’s *you.*")]),
    ("myth", 5, [(0, "Everyone blames your *skin pH.*"), (2.5, "Scientists say… probably *not.*")]),
    ("time", 6, [(0, "Reason one: perfume *changes over time.*"), (3, "You smelled hers hours in. You smelled yours at *minute one.*")]),
    ("pyr", 5, [(0, "Light *top notes* hit first…"), (2.5, "…the deep *base notes* show up hours later.")]),
    ("heat", 5, [(0, "Reason two: *heat.*"), (2.5, "Heat makes the light notes evaporate *faster.*")]),
    ("skin", 6, [(0, "Reason three: *dry skin.*"), (3, "Moisturised skin can help scent *last longer.*")]),
    ("print", 6, [(0, "And the big one: *your own scent.*"), (3, "Every body smells a little different, almost like a *fingerprint.*")]),
    ("twist", 4, [(0, "So it was never *you.*"), (2, "It just wasn’t *your* perfume.")]),
    ("send", 4, [(0, "Send this to the friend whose perfume you keep *stealing.*")]),
    ("promo", 5, [(0, "Somewhere, there’s one that smells like *you.*"), (2.5, "The *quiz* finds it.")]),
    ("aend", 5, []),
]
L.setup(PL)
L.CARDS["aend"] = c_end
L.SCENES.update(doubt=s_doubt, hook=s_hook, myth=s_myth, time=s_time, pyr=s_pyr, heat=s_heat, skin=s_skin, print=s_print, twist=s_twist,
                send=lambda p, t, D: PC.send_scene(p, t, D, "the perfume thief"))
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False
L.POST_SCENE = sketch.post
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        names = sys.argv[2:] or None
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.3, 0.85) if not names or n in names]
        L.stills(ts, "e3")
    else:
        L.run(L.OUT + "perfume_facts_ep3_silent.mp4")
