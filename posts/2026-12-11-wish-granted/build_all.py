# Wish Granted: all six powers + perfume twist (hand-drawn stick figures), 11 Dec 2026
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
import sketch
import build_riya as R
from build_riya import eout, spring, cam

SEMI = lambda s: MON(s, "SemiBold")

def bubble(p, x, y, text, u, size=36, tail=None, think=False, font=None, col=INK, w=None):
    if u <= 0: return
    f = (font or SEMI)(size); tw = f.getlength(text); bw = (w or tw) + 50; bh = size + 40
    sc = eob(min(1, u)); a = int(255 * min(1, u * 2))
    p.rrect(x - bw / 2 * sc, y - bh / 2 * sc, x + bw / 2 * sc, y + bh / 2 * sc, bh / 2 * sc, 4, INK + (a,), WHITE + (a,))
    if tail:
        if think:
            for i, r in enumerate((10, 7)):
                q = (i + 1) / 3; p.circle((lerp(x, tail[0], q + 0.1), lerp(y + bh / 2, tail[1], q + 0.1)), r * sc, 3, INK + (a,), fill=WHITE + (a,))
        else:
            p.poly([(x - 14, y + bh / 2 * sc - 2), (x + 14, y + bh / 2 * sc - 2), tail], fill=WHITE + (a,), col=INK + (a,), w=4)
            p.line([(x - 12, y + bh / 2 * sc - 1), (x + 12, y + bh / 2 * sc - 1)], 6, WHITE + (a,))
    if u > 0.6: p.text((x, y), text, font or SEMI, size * sc, col + (a,))

def poof(p, x, y, t0, t, s=1.0):
    q = (t - t0) / 0.5
    if q <= 0 or q >= 1: return
    for i in range(8):
        a = i * 0.785; d = 30 + 90 * eout(q)
        p.circle((x + d * math.cos(a) * s, y + d * math.sin(a) * s), (26 - 14 * q) * s, 0, fill=(220, 212, 196, int(230 * (1 - q))))
    p.circle((x, y), (40 + 110 * eout(q)) * s, 4, GOLD + (int(255 * (1 - q)),))

def car(p, x, base, s=1.0, col=(250, 246, 236)):
    p.dot((x - 70 * s, base - 22 * s), 22 * s, INK); p.dot((x + 70 * s, base - 22 * s), 22 * s, INK)
    p.dot((x - 70 * s, base - 22 * s), 8 * s, PAPER); p.dot((x + 70 * s, base - 22 * s), 8 * s, PAPER)
    p.poly([(x - 120 * s, base - 30 * s), (x + 120 * s, base - 30 * s), (x + 120 * s, base - 80 * s), (x + 60 * s, base - 90 * s), (x + 30 * s, base - 140 * s),
            (x - 60 * s, base - 140 * s), (x - 90 * s, base - 90 * s), (x - 120 * s, base - 85 * s)], fill=col, col=INK, w=5)
    p.poly([(x - 50 * s, base - 130 * s), (x + 22 * s, base - 130 * s), (x + 45 * s, base - 92 * s), (x - 75 * s, base - 92 * s)], fill=(214, 230, 232), col=INK, w=4)

def cat(p, x, base, t, s=1.0):
    p.circle((x, base - 50 * s), 0, 0)
    p.line(p.bez((x + 60 * s, base - 30 * s), (x + 120 * s, base - 40 * s), (x + 110 * s, base - 130 * s + 10 * math.sin(t * 3) * s), (x + 90 * s, base - 140 * s)), 7 * s)
    p.rrect(x - 70 * s, base - 80 * s, x + 70 * s, base, 40 * s, 6, INK, (236, 226, 206))
    hc = (x - 60 * s, base - 100 * s); p.circle(hc, 38 * s, 6, INK, fill=(236, 226, 206))
    for sx in (-1, 1): p.poly([(hc[0] + sx * 12 * s, hc[1] - 30 * s), (hc[0] + sx * 34 * s, hc[1] - 60 * s), (hc[0] + sx * 36 * s, hc[1] - 18 * s)], fill=(236, 226, 206), col=INK, w=5)
    for sx in (-1, 1): p.dot((hc[0] + sx * 13 * s, hc[1] - 4 * s), 5 * s)
    for sx in (-1, 1):
        for dy in (-4, 6): p.line([(hc[0] + sx * 20 * s, hc[1] + 10 * s), (hc[0] + sx * 56 * s, hc[1] + (6 + dy) * s)], 2.5, INK)

def person(p, x, base=1460, s=1.0, **kw): return fig(p, x, base, s, **kw)

def walk(t, f=9): ph = t * f; return dict(legs=(0.3 * math.sin(ph), -0.3 * math.sin(ph)), arms=((-0.3 * math.sin(ph), -0.3 * math.sin(ph)), (0.3 * math.sin(ph), 0.3 * math.sin(ph))))

# ---------------- hook ----------------
CAST = [(200, ("pony",), WHITE), (330, (), None), (460, ("bun",), WHITE), (620, ("hat",), None), (750, (), None), (880, ("bob", "flower"), WHITE)]
def s_hook(p, t, D):
    cam(p, 1.3 + 0.04 * t / D)
    ground(p)
    for i, (x, acc, dr) in enumerate(CAST):
        hop = -16 * max(0, math.sin(math.pi * min(1, max(0, (t - 0.6 - i * 0.12) / 0.3))))
        J = person(p, x, 1460 + hop, 0.8, look=0, acc=acc, dress=dr, eyes="wide" if t > 2.2 else "dot", mouth="smile" if t < 2.2 else "o")
        tt = t - 0.3 - i * 0.12
        if 0 < tt < 0.6:
            yy = lerp(760, J["hc"][1] - 40, eout(tt / 0.5)); sparkle(p, x, yy, 18, GOLD, int(255 * (1 - ss((tt - 0.4) / 0.2))), 4)

# ---------------- Arjun: teleport ----------------
def s_traffic(p, t, D):
    cam(p, 1.15)
    ground(p)
    for i, x in enumerate((140, 420, 700, 980)):
        car(p, x + 3 * math.sin(t * 20 + i), 1460, 0.9, (250, 246, 236) if i != 1 else (236, 214, 160))
    hc = (410 + 3 * math.sin(t * 20 + 1), 1345); p.circle(hc, 16, 4, INK, fill=PAPER); p.dot((hc[0] + 6, hc[1] - 2), 3); p.dot((hc[0] + 12, hc[1] - 2), 3)
    for i in range(3):
        tt = (t * 1.3 + i * 0.33) % 1
        p.text((180 + i * 330, 1180 - 40 * tt), "HONK", lambda s: MON(s, "ExtraBold"), 34, RED + (int(255 * (1 - tt)),))

def s_tele(p, t, D):
    cam(p, 1.1)
    ground(p)
    if t < 1.2:
        for i, x in enumerate((140, 420, 700, 980)): car(p, x, 1460, 0.9, (250, 246, 236) if i != 1 else (236, 214, 160))
        if t < 0.6: p.circle((410, 1345), 16, 4, INK, fill=PAPER)
        poof(p, 420, 1330, 0.55, t, 0.6)
    else:
        tt = t - 1.2
        p.line([(250, 1300), (830, 1300)], 9); p.line([(290, 1300), (290, 1460)], 7); p.line([(790, 1300), (790, 1460)], 7)
        p.rrect(620, 880, 940, 1100, 6, 5, INK, WHITE); p.line([(660, 1060), (720, 1000), (790, 1030), (900, 930)], 6, GOLD)
        for x, acc in ((320, ("bun",)), (720, ("hat",))): fig(p, x, 1460, 0.8, look=1 if x < 540 else -1, acc=acc, eyes="wide" if tt > 0.4 else "dot")
        poof(p, 520, 1240, 0.0, tt, 0.7)
        if tt > 0.2: fig(p, 520, 1460, 0.8, look=0, mouth="smile")

def s_hungry(p, t, D):
    tk = 3 * BEAT
    if t < tk:
        cam(p, 1.15)
        ground(p); p.line([(250, 1300), (830, 1300)], 9); p.line([(290, 1300), (290, 1460)], 7); p.line([(790, 1300), (790, 1460)], 7)
        for x, acc in ((320, ("bun",)), (720, ("hat",))): fig(p, x, 1460, 0.8, look=1 if x < 540 else -1, acc=acc)
        J = fig(p, 520, 1460, 0.8, look=0, eyes="dot", mouth="o" if t > 0.8 else None)
        u = ss((t - 0.5) / 0.4)
        bubble(p, 660, 1030, "samosa…", u, 46, tail=(J["hc"][0] + 30, J["hc"][1] - 30), think=True, font=BOD)
        poof(p, 520, 1240, tk - 0.4, t, 0.7)
    else:
        tt = t - tk; cam(p, 1.15 + 0.04 * tt)
        ground(p)
        p.rrect(140, 1250, 520, 1460, 6, 6, INK, (236, 226, 206)); p.rrect(180, 1210, 300, 1250, 4, 5, INK, (90, 90, 90))
        for i in range(3):
            ph = (tt * 0.8 + i * 0.33) % 1; p.line(p.bez((220 + i * 20, 1200), (200 + i * 20, 1150 - 40 * ph), (240 + i * 20, 1110 - 60 * ph)), 4, LINE2 + (int(200 * (1 - ph)),))
        N = fig(p, 380, 1460, 0.9, look=1, lean=-0.1, acc=("bun",), dress=(240, 232, 214), mouth="smile", arms=((-0.6, -1.2), (0.6, 1.2)))
        R_ = R  # noqa
        from story_extra import glasses
        glasses(p, N, 1, 0.9)
        poof(p, 680, 1250, 0.0, tt, 0.7)
        if tt > 0.15:
            A = fig(p, 680, 1460, 0.9, look=-1, eyes="wide", mouth="smile", arms=((-1.2, -1.6), (0.3, 0.2)))
            h = A["hands"][0]; p.circle((h[0] - 10, h[1] - 6), 30, 4, INK, fill=WHITE); p.poly([(h[0] - 28, h[1] - 10), (h[0] + 6, h[1] - 10), (h[0] - 10, h[1] - 38)], fill=(214, 170, 90), col=INK, w=3)

# ---------------- Meera: mind reading ----------------
def s_meera(p, t, D):
    cam(p, 1.35)
    ground(p)
    J = fig(p, 540, 1460, 1.0, look=0, acc=("bun",), dress=WHITE, eyes="wide" if t > 1.4 else "dot", mouth="smile")
    for i in range(6):
        a = i * 1.047 + t * 2; r = 90 + 10 * math.sin(t * 4 + i)
        sparkle(p, J["hc"][0] + r * math.cos(a), J["hc"][1] + 0.5 * r * math.sin(a) - 20, 12, GOLD, int(255 * ss(t / 0.5)), 3)

THOUGHTS = [("Did I leave the gas on?", 230, 900), ("Is this my stop?", 760, 860), ("Dinner mein kya hai?", 300, 1010), ("Did I leave the gas on?", 800, 980),
            ("Why is he so close?", 520, 820), ("Gas…?", 900, 1090), ("Did I leave the GAS ON?", 470, 1110)]
def s_metro(p, t, D):
    p.k = 1.0
    p.rrect(50, 760, 1030, 1500, 30, 7, INK, (246, 242, 232))
    for x in (120, 420, 720): p.rrect(x, 800, x + 240, 960, 14, 5, INK, (222, 232, 232))
    p.line([(60, 1000), (1020, 1000)], 5, LINE2)
    for x in range(140, 1000, 120): p.line([(x, 1000), (x, 1040)], 3, LINE2); p.circle((x, 1056), 14, 3, LINE2)
    sway = 6 * math.sin(t * 2.5)
    xs = [150, 280, 410, 670, 800, 930]
    for i, x in enumerate(xs): fig(p, x + sway, 1480, 0.78, look=(-1) ** i * 0.6, acc=(("hat",), (), ("bob",), ("bun",), (), ("pony",))[i], arms=((-0.3, -0.2), (2.6, 3.0)) if i % 2 else ((-2.6, -3.0), (0.3, 0.2)))
    cover = ss((t - 2.0) / 0.3)
    M = fig(p, 540 + sway, 1480, 0.85, look=0, acc=("bun",), dress=WHITE, eyes="wide", mouth="o" if cover > 0.5 else None,
            arms=((lerp(-0.3, -2.4, cover), lerp(-0.2, 0.6, cover)), (lerp(0.3, 2.4, cover), lerp(0.2, -0.6, cover))))
    n = int(min(len(THOUGHTS), max(0, (t - 0.2) / 0.42 + 1)))
    for i in range(n):
        txt, x, y = THOUGHTS[i]; u = ss((t - 0.2 - i * 0.42) / 0.25)
        bubble(p, x, y, txt, u, 33, font=BOD)

def s_cat(p, t, D):
    cam(p, 1.25)
    ground(p)
    fig(p, 330, 1460, 1.0, look=1, acc=("bun",), dress=WHITE, eyes="wide", mouth="o")
    cat(p, 700, 1460, t, 1.1)
    bubble(p, 700, 1060, "Feed me, peasant.", ss((t - 0.4) / 0.3), 40, tail=(660, 1300), think=True, font=BOD)

# ---------------- Kabir: never tired ----------------
def s_tired(p, t, D):
    cam(p, 1.25)
    ground(p)
    y = 0.5 + 0.5 * math.sin(t * 3)
    J = fig(p, 540, 1460, 1.0, look=0, acc=("hat",), lean=0.12 * y, eyes="bliss" if t < 1.8 else "wide", mouth="o" if t < 1.8 else "smile")
    if t < 1.8: p.text((680, 1050), "z", BOD, 50 + 20 * y, LINE2)
    else:
        for i in range(6):
            a = i * 1.047 + t * 3; sparkle(p, J["hc"][0] + 90 * math.cos(a), J["hc"][1] + 45 * math.sin(a), 12, GOLD, 255, 3)

def s_binge(p, t, D):
    cam(p, 1.15)
    ground(p)
    p.rrect(560, 980, 980, 1240, 10, 7, INK, (40, 40, 44)); p.line([(770, 1240), (770, 1300)], 6); p.line([(700, 1300), (840, 1300)], 6)
    fl = (int(t * 8) % 3)
    p.rrect(580, 1000, 960, 1220, 6, 0, None, ((210, 190, 140), (170, 190, 210), (200, 160, 160))[fl])
    p.rrect(100, 1320, 500, 1460, 30, 6, INK, (226, 200, 160)); p.rrect(100, 1260, 160, 1460, 20, 6, INK, (226, 200, 160))
    fig(p, 300, 1360, 0.8, look=1, acc=("hat",), eyes="wide", legs=(1.3, 0.9), arms=((-0.4, -0.3), (1.0, 1.4)))
    c = (220, 920); p.circle(c, 70, 6, INK, fill=WHITE)
    for i, (ln, sp) in enumerate(((50, 3.0), (36, 0.25))):
        a = t * sp * 6; p.line([c, (c[0] + ln * math.sin(a), c[1] - ln * math.cos(a))], 6 - i * 2)
    days = ["MON", "TUE", "WED"]; d = days[min(2, int(t / (D / 3.0)))]
    p.rrect(330, 860, 470, 980, 8, 5, INK, WHITE); p.rrect(330, 860, 470, 895, 8, 0, None, RED); p.text((400, 935), d, lambda s: MON(s, "Bold"), 36, INK)

STALLS = list("DAEBC")
def s_market(p, t, D):
    p.k = 1.0
    ground(p)
    order = sorted(range(5), key=lambda i: STALLS[i])
    u = eout((t - 0.6) / 1.4)
    for i, ch in enumerate(STALLS):
        tgt = order.index(i); x = lerp(130 + i * 205, 130 + tgt * 205, u); hop = -60 * math.sin(math.pi * min(1, max(0, (t - 0.6) / 1.4)))
        p.rrect(x - 85, 1240 + hop, x + 85, 1460 + hop * 0, 6, 5, INK, (250, 246, 236))
        p.poly([(x - 100, 1240 + hop), (x + 100, 1240 + hop), (x + 80, 1180 + hop), (x - 80, 1180 + hop)], fill=GOLD if i % 2 else (236, 214, 160), col=INK, w=5)
        p.text((x, 1215 + hop), ch, lambda s: MON(s, "ExtraBold"), 44, INK)
    K = fig(p, 540, 1480, 0.8, look=0, acc=("hat",), mouth="smile", arms=((-0.6, -1.4), (0.6, 1.4)))
    h = K["hands"][0]; p.rrect(h[0] - 10, h[1] - 60, h[0] + 70, h[1] + 10, 6, 4, INK, WHITE)
    for i in range(3): p.line([(h[0] + 2, h[1] - 44 + i * 18), (h[0] + 56, h[1] - 44 + i * 18)], 3, LINE2)
    p.text((540, 860), "CHANDNI CHOWK", lambda s: MON(s, "Bold"), 30, LINE2)

# ---------------- Dev: invisible ----------------
def wedding_bg(p, t):
    ground(p)
    cx, base, r = 540, 1460, 400
    arch = [(cx + r * math.cos(a), base - 300 - r * 0.8 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    p.line([(cx + r, base), (cx + r, base - 300)], 5, LINE2); p.line([(cx - r, base), (cx - r, base - 300)], 5, LINE2); p.line(arch, 5, LINE2)
    for i in range(15):
        a = math.pi * (i + 0.5) / 15; p.dot((cx + r * math.cos(a), base - 300 - r * 0.8 * math.sin(a) + 18), 9, GOLD + (int(255 * (0.6 + 0.4 * math.sin(t * 5 + i))),))

def chair(p, x, base=1460):
    p.line([(x - 50, base - 110), (x + 50, base - 110)], 7); p.line([(x - 45, base - 110), (x - 45, base)], 6); p.line([(x + 45, base - 110), (x + 45, base)], 6)
    p.line([(x + 45, base - 110), (x + 50, base - 260)], 6); p.line([(x - 45, base - 110), (x - 40, base - 260)], 6); p.line([(x - 40, base - 260), (x + 50, base - 260)], 6)

def aunty(p, x, t, walking=False, mouth="o", look=1):
    kw = walk(t) if walking else dict(arms=((-0.3, -0.2), (1.2, 1.8)))
    J = fig(p, x, 1460, 1.0, look=look, acc=("bun",), dress=(196, 70, 80), mouth=mouth, **kw)
    hc = J["hc"]; p.dot((hc[0], hc[1] - 18), 5, RED)
    for sx in (-1, 1): p.circle((hc[0] + sx * 30, hc[1] + 22), 7, 3, GOLD)
    return J

def s_dev(p, t, D):
    cam(p, 1.3)
    wedding_bg(p, t)
    chair(p, 620)
    fig(p, 620, 1350, 0.9, look=-1, legs=(1.3, 0.9), arms=((-0.6, -0.2), (0.6, 0.2)), eyes="wide" if t > 1.6 else "dot")
    aunty(p, lerp(-80, 260, eout(t / 2.4)), t, walking=t < 2.4, mouth="smile")

def s_vanish(p, t, D):
    cam(p, 1.3)
    wedding_bg(p, t)
    chair(p, 620)
    fade = ss((t - 0.3) / 0.8)
    if fade < 1:
        a = int(255 * (1 - fade))
        J = fig(p, 620, 1350, 0.9, look=-1, legs=(1.3, 0.9), arms=((-0.6, -0.2), (0.6, 0.2)), eyes="wide", w=7 * (1 - fade) + 0.5)
        for i in range(8):
            q = (t * 1.5 + i / 8) % 1; sparkle(p, 620 + 80 * math.cos(i), 1180 - 140 * q, 10, GOLD, int(a * (1 - q)), 3)
    aunty(p, 300, t, mouth="o" if (t * 6) % 1 < 0.5 else "smile")
    tq = 4 * BEAT
    if t > tq:
        bubble(p, 560, 1010, "Beta, shaadi kab karoge?", ss((t - tq) / 0.3), 34, tail=(380, 1180), font=BOD)

# ---------------- Sana: rewind ----------------
def restaurant(p, t, sana_mouth=None, facepalm=0.0):
    ground(p)
    p.line([(330, 1300), (750, 1300)], 9); p.line([(370, 1300), (370, 1460)], 7); p.line([(710, 1300), (710, 1460)], 7)
    p.circle((470, 1285), 40, 0, fill=None); p.rrect(420, 1270, 520, 1296, 12, 4, INK, WHITE)
    chair(p, 300)
    S = fig(p, 300, 1350, 0.9, look=1, acc=("bob", "flower"), dress=WHITE, legs=(1.3, 0.9), mouth=sana_mouth, eyes="wide" if facepalm > 0.5 else "dot",
            arms=((-0.4, -0.2), (lerp(0.8, 2.6, facepalm), lerp(1.4, -3.0, facepalm))))
    W_ = fig(p, 830, 1460, 1.0, look=-1, mouth="smile", arms=((-1.4, -1.8), (0.3, 0.2)))
    nk = W_["neck"]; p.poly([(nk[0] - 16, nk[1] + 6), (nk[0], nk[1] + 14), (nk[0] - 16, nk[1] + 22)], fill=INK, w=0); p.poly([(nk[0] + 16, nk[1] + 6), (nk[0], nk[1] + 14), (nk[0] + 16, nk[1] + 22)], fill=INK, w=0)
    h = W_["hands"][0]; p.line([(h[0] - 70, h[1]), (h[0] + 10, h[1])], 6); p.circle((h[0] - 30, h[1] - 18), 22, 4, INK, fill=WHITE)
    return S, W_

def s_sana(p, t, D):
    cam(p, 1.3)
    restaurant(p, t, sana_mouth="smile")
    if t > 1.2: p.text((300, 1000), "?!", lambda s: MON(s, "ExtraBold"), 60 * eob(min(1, (t - 1.2) / 0.3)), GOLDT)

def s_rewind(p, t, D):
    cam(p, 1.3)
    tr = 4 * BEAT
    loop_t = 1.1
    if t < tr:
        S, W_ = restaurant(p, t, sana_mouth="o" if t > 1.1 else "smile")
        bubble(p, 800, 1000, "Enjoy your meal!", ss((t - 0.2) / 0.3), 32, tail=(820, 1130), font=BOD)
        bubble(p, 340, 1060, "You too!", ss((t - 1.2) / 0.3), 34, tail=(320, 1170), font=BOD)
    else:
        tt = t - tr
        ph = (tt % loop_t) / loop_t
        S, W_ = restaurant(p, t, sana_mouth="o" if ph > 0.5 else "smile", facepalm=ss((tt - 2.0) / 0.3))
        bubble(p, 800, 1000, "Enjoy your meal!", 1.0 if ph < 0.85 else 0, 32, tail=(820, 1130), font=BOD)
        if ph > 0.5: bubble(p, 340, 1060, "You too!", 1.0, 34, tail=(320, 1170), font=BOD)
        if ph > 0.85:
            for i in range(6): p.line([(60, 800 + i * 120 + 20 * math.sin(t * 40 + i)), (1020, 800 + i * 120 + 20 * math.sin(t * 40 + i))], 3, LINE2 + (90,))
            p.text((540, 860), "◀◀", MON, 90, INK)
        n = int(1 + 3999 * min(1, eout(tt / 2.2)))
        p.rrect(380, 760, 700, 840, 18, 5, INK, WHITE); p.text((540, 800), f"REWIND × {n:,}", lambda s: MON(s, "Bold"), 32, INK)

# ---------------- finale ----------------
def s_last(p, t, D):
    cam(p, 1.3 + 0.04 * t / D)
    ground(p)
    xs = [120, 250, 380, 690, 820, 950]
    u = t / D; gx = lerp(-100, 1180, u)
    wisp(p, gx - 20, 1260, gx - 520, 1270, t, amp=24, w0=10)
    for i, (x, (cx_, acc, dr)) in enumerate(zip(xs, CAST)):
        turned = gx > x + 30
        J = fig(p, x, 1460, 0.75, look=1 if turned else -0.4, acc=acc, dress=dr, eyes="wide" if turned else "dot", mouth="smile" if turned else None)
        if turned and gx - x < 300: heart(p, x + 10, J["hc"][1] - 70 - (gx - x - 30) * 0.15, 12, GOLD, 4)
    fig(p, gx, 1460, 0.95, look=1, mouth="smile", **walk(t))

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    d.text((W / 2, 760), "WISH GRANTED", font=MON(84, "ExtraBold"), fill=GOLDT + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.3) / 0.35)
    d.text((W / 2, 870), "Which power would you pick?", font=BOD(58), fill=INK + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.8) / 0.35)
    d.line([(W / 2 - 70, 960), (W / 2 + 70, 960)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1030), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")
    d.text((W / 2, 1095), "O-17, Lajpat Nagar-II  ·  R Cube Monad Mall, Noida", font=MON(28, "Medium"), fill=LINE2 + (int(255 * u3),), anchor="mm")

PL = [
    ("hook", 5, [(0, "Six people got the superpower they always *wished for.*"), (3, "It went exactly as badly as you think.")]),
    # Riya
    ("eat", 4, [(0, "Riya wished she could *eat anything.*")]),
    ("anything", 6, [(0, "Wish granted. Pizza. The box. The plate."), (4, "The *table.*")]),
    ("grenade", 5, [(0, "Even a *grenade.*")]),
    ("bathroom", 6, [(0, "Eating it is easy…"), (2.5, "…the hard part is the *bathroom.*")]),
    ("boom", 7, [(0, "Every morning is a *bomb disposal mission.*")]),
    # Arjun
    ("traffic", 4, [(0, "Arjun wished he could skip *Delhi traffic.*")]),
    ("tele", 5, [(0, "Wish granted. He teleports wherever he *thinks of.*")]),
    ("hungry", 7, [(0, "Mid-meeting, he thought *“samosa…”*"), (3, "Poof. Nani’s kitchen. *In Lucknow.*")]),
    # Meera
    ("meera", 4, [(0, "Meera wished she could *read minds.*")]),
    ("metro", 7, [(0, "Wish granted. Delhi Metro. Rush hour."), (3, "*Every* thought. At once.")]),
    ("cat", 5, [(0, "Her cat only thinks one thing.")]),
    # Kabir
    ("tired", 4, [(0, "Kabir wished he’d *never feel tired.*")]),
    ("binge", 5, [(0, "He finished every show on every app by *Wednesday.*")]),
    ("market", 5, [(0, "By Friday, he’d alphabetised *Chandni Chowk.*")]),
    # Dev
    ("dev", 5, [(0, "Dev wished he could turn *invisible* at weddings.")]),
    ("vanish", 8, [(0, "Wish granted. He vanished the second an aunty walked over."), (4, "She asked the *empty chair* anyway.")]),
    # Sana
    ("sana", 4, [(0, "Sana wished she could *undo* embarrassing moments.")]),
    ("rewind", 9, [(0, "The waiter said “Enjoy your meal.” She said *“You too.”*"), (4, "Rewind. *4,000 times.* Still “You too.”")]),
    # twist
    ("last", 7, [(0, "And the last guy wished for one thing:"), (3, "that everyone would *remember him* after he left.")]),
    ("promo", 6, [(0, "Turns out, that’s not a superpower."), (3, "It’s a *perfume.*")]),
    ("wend2", 5, []),
]
L.setup(PL)
L.CARDS["wend2"] = c_end
L.SCENES.update(hook=s_hook, traffic=s_traffic, tele=s_tele, hungry=s_hungry, meera=s_meera, metro=s_metro, cat=s_cat, tired=s_tired, binge=s_binge,
                market=s_market, dev=s_dev, vanish=s_vanish, sana=s_sana, rewind=s_rewind, last=s_last)
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False
L.POST_SCENE = sketch.post
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        names = sys.argv[2:] or None
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.3, 0.8) if not names or n in names]
        L.stills(ts, "wa")
    else:
        L.run(L.OUT + "wish_granted_silent.mp4")
