# "Wish Granted… But": five superpowers with a catch, super-smell twist ending (hand-drawn), 11 Dec 2026
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-09-bouncy-castle")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
import sketch
from build_riya import eout, spring, cam, table
from build_all import bubble, poof, walk, car
from build_bounce import dial, delhi_row, arrow
from story_extra import glasses

STINK = (118, 150, 70)
def gurgle(p, x, y, t, a=255):
    for i in range(2):
        r = 10 + i * 9; p.line([(x + r * math.cos(q + t * 8), y + r * math.sin(q + t * 8) * 0.8) for q in np.linspace(0, 4.5, 16)], 3, STINK + (a,))

def sky_lines(p, t, k=1.0):
    rng = random.Random(2)
    for i in range(16):
        y = rng.uniform(760, 1500); x = (rng.uniform(0, 1400) - t * 1800 * k) % 1400 - 200
        p.line([(x, y), (x + 120, y)], 3, LINE2 + (140,))

def flyer(p, x, y, t, s=1.0, sweat=True, clutch=True):
    J = fig(p, x, y, s, look=1, lean=1.25, eyes="wide", mouth="o", legs=(-1.35, -1.6), arms=((1.0, 1.6), (1.3, 1.9)) if clutch else ((2.6, 2.9), (2.4, 2.8)))
    if sweat:
        hc = J["hc"]
        for i in range(2):
            ph = (t * 2 + i * 0.5) % 1; p.dot((hc[0] - 40 - ph * 40, hc[1] - 20 + i * 14), 6, (120, 160, 200, int(255 * (1 - ph))))
    gurgle(p, J["hip"][0] + 30, J["hip"][1] - 20, t)
    return J

def cabin(p, x, base, door=0.0, shake=0.0, t=0):
    ox = shake * 5 * math.sin(t * 60)
    p.rrect(x - 80 + ox, base - 260, x + 80 + ox, base, 10, 6, INK, (170, 196, 214))
    p.rrect(x - 90 + ox, base - 290, x + 90 + ox, base - 250, 14, 6, INK, (150, 176, 196))
    p.text((x + ox, base - 210), "WC", lambda s: MON(s, "Bold"), 36, INK)
    p.line([(x - 50 + ox, base - 120), (x - 50 + ox, base - 80)], 6)

# ---------- hook ----------
CAST5 = [(220, (), None), (370, ("hat",), None), (540, (), None), (710, ("hat",), None), (860, ("bun",), WHITE)]
def s_hook(p, t, D):
    cam(p, 1.3 + 0.04 * t / D)
    ground(p)
    for i, (x, acc, dr) in enumerate(CAST5):
        tt = t - 0.3 - i * 0.15
        J = fig(p, x, 1460, 0.85, look=0, acc=acc, dress=dr, mouth="smile" if t < 2.0 else "o", eyes="dot" if t < 2.0 else "wide")
        if 0 < tt < 0.6: sparkle(p, x, lerp(760, J["hc"][1] - 40, eout(tt / 0.5)), 18, GOLD, int(255 * (1 - ss((tt - 0.4) / 0.2))), 4)
        if t > 2.0: p.text((x, J["hc"][1] - 70), "?", BOD, 50 * eob(min(1, (t - 2.0 - i * 0.08) / 0.3)), GOLDT)

# ---------- 1. flying ----------
def s_fly1(p, t, D):
    cam(p, 1.3)
    delhi_row(p, 1460, -40); ground(p, 1460, 20, 1060)
    J = fig(p, 540, 1460, 1.0, look=0, eyes="dot", mouth="smile", arms=((-0.5, -2.6), (0.5, 2.6)) if t > 1.0 else ((-0.3, -0.2), (0.3, 0.2)))
    for i in range(6):
        a = i * 1.047 + t * 2; sparkle(p, J["hc"][0] + 90 * math.cos(a), J["hc"][1] + 45 * math.sin(a), 12, GOLD, int(255 * ss((t - 0.8) / 0.4)), 3)

def s_fly2(p, t, D):
    cam(p, 1.25)
    delhi_row(p, 1460, -40); ground(p, 1460, 20, 1060)
    up = eout(t / 1.4); y = lerp(1460, 1250, up)
    tc = 3 * BEAT
    if t < tc:
        fig(p, 540, y, 1.0, look=0, mouth="smile", legs=(0.1, -0.1), arms=((-2.4, -2.8), (2.4, 2.8)))
    else:
        tt = t - tc
        J = fig(p, 540 + 4 * math.sin(t * 30), y, 1.0, look=0, eyes="wide", mouth="o", legs=(0.05, -0.05), arms=((-0.9, 1.4), (0.9, -1.4)))
        gurgle(p, J["hip"][0], J["hip"][1] - 30, t)
        p.text((700, 1100), "grrrgle", BOD, 44 * eob(min(1, tt / 0.3)), STINK)

def s_fly3(p, t, D):
    p.k = 1.0
    pan = t * 400
    for i in range(10):
        x = (i * 170 - pan * 0.4) % 1700 - 300; h = 180 + (i * 61) % 160
        p.line([(x, 1460), (x, 1460 - h), (x + 130, 1460 - h), (x + 130, 1460)], 4, LINE2 + (150,))
    ground(p, 1460, 20, 1060); sky_lines(p, t)
    land = 3.0
    cx = lerp(1300, 760, eout(t / land))
    cabin(p, cx, 1460, shake=1.0 if t > land + 0.3 else 0, t=t)
    p.rrect(140, 860, 440, 940, 10, 5, INK, (236, 214, 160)); p.text((290, 900), "WC → 2 km", lambda s: MON(s, "Bold"), 34, INK)
    if t < land:
        flyer(p, lerp(260, cx - 60, eout(t / land) ** 2), lerp(1150, 1260, eout(t / land)), t, 0.85)
    elif t < land + 0.25:
        poof(p, cx, 1300, land, t, 0.8)
    else:
        for i in range(4):
            a = t * 4 + i * 1.57; sparkle(p, cx + 120 * math.cos(a), 1120 + 30 * math.sin(a), 14, GOLD, 255, 3)
        p.text((cx, 1100 - 20 * math.sin(t * 3)), "ahhh…", BOD, 46, INK)

# ---------- 2. teleport ----------
def clothes(p, x, base):
    p.poly([(x - 60, base), (x + 60, base), (x + 50, base - 30), (x - 50, base - 30)], fill=(150, 176, 196), col=INK, w=5)
    p.poly([(x - 40, base - 30), (x + 44, base - 30), (x + 30, base - 62), (x - 30, base - 62)], fill=(236, 214, 160), col=INK, w=5)
    p.rrect(x + 60, base - 20, x + 100, base, 6, 4, INK, INK)

def s_tp1(p, t, D):
    cam(p, 1.3)
    ground(p)
    J = fig(p, 540, 1460, 1.0, look=0, mouth="smile")
    glasses(p, J, 0, 1.0)
    p.rrect(J["neck"][0] - 34, J["neck"][1] + 4, J["neck"][0] + 34, J["hip"][1] - 10, 10, 5, INK, (236, 214, 160))
    for i in range(6):
        a = i * 1.047 + t * 2; sparkle(p, J["hc"][0] + 90 * math.cos(a), J["hc"][1] + 45 * math.sin(a), 12, GOLD, int(255 * ss((t - 0.6) / 0.4)), 3)

def s_tp2(p, t, D):
    tc = 3 * BEAT
    if t < tc:
        cam(p, 1.3); ground(p)
        if t < 0.8:
            J = fig(p, 540, 1460, 1.0, look=0, mouth="smile"); glasses(p, J, 0, 1.0)
            p.rrect(J["neck"][0] - 34, J["neck"][1] + 4, J["neck"][0] + 34, J["hip"][1] - 10, 10, 5, INK, (236, 214, 160))
        poof(p, 540, 1300, 0.75, t, 0.9)
        if t > 0.9:
            u = eout((t - 0.9) / 0.5); clothes(p, 540, lerp(1300, 1460, u))
    else:
        tt = t - tc; cam(p, 1.2)
        ground(p); eiffel(p, 820, 1460, 520)
        poof(p, 470, 1300, 0.0, tt, 0.9)
        if tt > 0.15:
            J = fig(p, 470, 1460, 1.0, look=1, eyes="wide", mouth="o", arms=((-0.9, 1.2), (0.9, -1.2)))
            glasses(p, J, 1, 1.0)
            nk, hp = J["neck"], J["hip"]
            p.rrect(nk[0] - 90, (nk[1] + hp[1]) / 2 - 22, nk[0] + 90, (nk[1] + hp[1]) / 2 + 22, 6, 0, None, INK)
            p.text((nk[0], (nk[1] + hp[1]) / 2), "CENSORED", lambda s: MON(s, "ExtraBold"), 28, GOLD)
        for i, x in enumerate((180, 280)):
            fig(p, x, 1460, 0.8, look=1, acc=(("hat",), ("bob",))[i], dress=WHITE if i else None, eyes="wide", mouth="o")

def s_tp3(p, t, D):
    cam(p, 1.2)
    for i in range(6):
        u = eob((t - 0.15 - i * 0.22) / 0.25)
        if u <= 0: continue
        x = 300 + (i % 3) * 240; y = 1090 + (i // 3) * 250
        p.rrect(x - 90, y - 110, x + 90, y + 110, 10, 5, INK, (120, 40, 50))
        p.text((x, y - 50), "PASSPORT", lambda s: MON(s, "Bold"), 22, GOLD)
        p.circle((x, y + 20), 34, 4, GOLD)
        sc = lerp(1.6, 1.0, ss((t - 0.3 - i * 0.22) / 0.12))
        if t > 0.3 + i * 0.22:
            p.rrect(x - 85 * sc, y - 28 * sc, x + 85 * sc, y + 28 * sc, 8, 5, RED, (255, 255, 255, 40))
            p.text((x, y), "BANNED", lambda s: MON(s, "ExtraBold"), 34 * sc, RED)

# ---------- 3. strength ----------
def truck(p, x, y, s=1.0):
    p.rrect(x - 160 * s, y - 120 * s, x + 60 * s, y, 8, 6, INK, (236, 214, 160))
    p.rrect(x + 60 * s, y - 90 * s, x + 160 * s, y, 10, 6, INK, (250, 246, 236)); p.rrect(x + 90 * s, y - 80 * s, x + 145 * s, y - 45 * s, 6, 4, INK, (214, 230, 232))
    for wx in (x - 110 * s, x - 30 * s, x + 110 * s): p.dot((wx, y + 10 * s), 24 * s, INK); p.dot((wx, y + 10 * s), 9 * s, PAPER)

def s_st1(p, t, D):
    cam(p, 1.25)
    ground(p)
    fl = spring(t - 0.4, 12, 5)
    J = fig(p, 540, 1460, 1.15, look=0, mouth="smile", arms=((-1.9, lerp(-0.6, -3.0, fl)), (1.9, lerp(0.6, 3.0, fl))), legs=(0.3, -0.3))
    for i in range(6):
        a = i * 1.047 + t * 2; sparkle(p, J["hc"][0] + 100 * math.cos(a), J["hc"][1] + 50 * math.sin(a), 12, GOLD, int(255 * ss((t - 0.6) / 0.4)), 3)

def s_st2(p, t, D):
    tc = 3 * BEAT
    cam(p, 1.15)
    ground(p)
    if t < tc:
        u = eout((t - 0.3) / 0.8)
        J = fig(p, 420, 1460, 1.15, look=0, mouth="smile", arms=((-2.6, -3.0), (2.6, 3.0)), legs=(0.3, -0.3))
        truck(p, 420 if u > 0.01 else 700, lerp(1460, J["hc"][1] - 60, u) if u > 0.01 else 1440, 0.9)
    else:
        tt = t - tc
        J = fig(p, 420, 1460, 1.15, look=1, mouth="smile", arms=((-0.3, -0.2), (1.3, 1.4)))
        hit = tt > 0.6
        F = fig(p, 680, 1460, 1.0, look=-1, eyes="wide" if hit else "dot", mouth="o" if hit else "smile", acc=("hat",) if not hit else (),
                arms=((-1.3, -1.4) if not hit else (-1.3, 0.6), (0.3, 0.2)))
        if hit:
            p.text((560, 1080), "CRACK", lambda s: MON(s, "ExtraBold"), 60 * eob(min(1, (tt - 0.6) / 0.25)), RED)
            q = min(1, (tt - 0.6) / 0.8); from story_extra import hat_at
            hat_at(p, 700 + 160 * q, 1040 - 200 * q + 260 * q * q, 30)

def s_st3(p, t, D):
    cam(p, 1.3)
    ground(p)
    for i in range(int(min(6, t / 0.45))):
        p.rrect(700 - 10 * i, 1440 - i * 14, 860 - 10 * i, 1452 - i * 14, 4, 3, INK, (40, 40, 44))
    sq = ss((t % 0.9 - 0.3) / 0.2)
    J = fig(p, 450, 1460, 1.15, look=1, eyes="wide" if sq > 0.6 else "dot", mouth="o" if sq > 0.6 else None, arms=((-0.3, -0.2), (0.7, 2.0)))
    h = J["hands"][1]
    ph = 70 * (1 - 0.85 * sq)
    p.rrect(h[0] - 4, h[1] - ph / 2, h[0] + 36, h[1] + ph / 2, 6, 4, INK, (40, 40, 44))
    if sq > 0.6: p.text((h[0] + 80, h[1] - 80), "crunch", BOD, 40, LINE2)

# ---------- 4. speed ----------
def s_sp1(p, t, D):
    cam(p, 1.3)
    ground(p)
    J = fig(p, 540, 1460, 1.0, look=1, acc=("hat",), mouth="smile", legs=(0.5, -0.5), arms=((-0.8, -1.6), (0.8, 1.6)), lean=0.15)
    for i in range(6):
        a = i * 1.047 + t * 2; sparkle(p, J["hc"][0] + 90 * math.cos(a), J["hc"][1] + 45 * math.sin(a), 12, GOLD, int(255 * ss((t - 0.6) / 0.4)), 3)

def s_sp2(p, t, D):
    p.k = 1.0
    ground(p)
    x = (lerp(-200, 1300, (t % 1.1) / 1.1))
    for i in range(10): p.line([(x - 120 - i * 40, 1300 + (i % 4) * 30), (x - 40 - i * 40, 1300 + (i % 4) * 30)], 4, LINE2 + (200 - i * 18,))
    for i in range(6):
        q = ((t % 1.1) / 1.1); p.circle((x - 140 - i * 50, 1450 - i * 6), 20 + i * 4, 0, fill=(214, 200, 170, int(180 - i * 25)))
    fig(p, x, 1460, 0.9, look=1, acc=("hat",), eyes="wide", lean=0.5, legs=(0.9, -0.9), arms=((-1.5, -2.2), (1.5, 2.2)))
    p.cx, p.cy = 540, 900; kk = p.k; p.k = 1.0
    dial(p, 540, 900, 110, 0.95, "", "500", "km/h")
    p.k = kk; p.cx, p.cy = 540, 1150

def s_sp3(p, t, D):
    cam(p, 1.2)
    ground(p)
    p.rrect(700, 1060, 900, 1460, 10, 6, INK, WHITE); p.line([(700, 1200), (900, 1200)], 5); p.line([(870, 1100), (870, 1170)], 6); p.line([(870, 1240), (870, 1320)], 6)
    cyc = 1.6; ph = (t % cyc) / cyc
    if ph < 0.12:
        x = lerp(-150, 620, ph / 0.12); fig(p, x, 1460, 1.0, look=1, acc=("hat",), lean=0.4, legs=(0.9, -0.9))
        for i in range(8): p.line([(x - 100 - i * 30, 1250 + i * 20), (x - 30 - i * 30, 1250 + i * 20)], 4, LINE2)
    elif ph < 0.85:
        J = fig(p, 620, 1460, 1.0, look=1, acc=("hat",), eyes="dot", mouth=None, arms=((-0.3, -0.2), (0.3, 0.2)))
        bubble(p, 620, 1000, "…why am I here?", ss((ph - 0.25) / 0.1), 34, tail=(J["hc"][0] + 20, J["hc"][1] - 40), think=True, font=BOD)
    else:
        x = lerp(620, -150, (ph - 0.85) / 0.15); fig(p, x, 1460, 1.0, look=-1, acc=("hat",), lean=-0.4, legs=(0.9, -0.9))

# ---------- 5. smell (twist) ----------
SOURCES = [(120, 900, "metro"), (960, 880, "nalla"), (110, 1250, "tiffin"), (980, 1240, "gym socks"), (540, 780, "garbage truck")]
def stinky(p, a, b, t, alpha=1.0, col=STINK):
    wisp(p, a[0], a[1], b[0], b[1], t, amp=26, w0=7, col=col, alpha=alpha)

def s_sm1(p, t, D):
    cam(p, 1.3)
    ground(p)
    J = fig(p, 540, 1460, 1.0, look=0, acc=("bun",), dress=WHITE, mouth="smile")
    p.line(p.bez((J["hc"][0], J["hc"][1] + 6), (J["hc"][0] + 12, J["hc"][1] + 14), (J["hc"][0], J["hc"][1] + 18)), 3)
    for i in range(6):
        a = i * 1.047 + t * 2; sparkle(p, J["hc"][0] + 90 * math.cos(a), J["hc"][1] + 45 * math.sin(a), 12, GOLD, int(255 * ss((t - 0.6) / 0.4)), 3)

def s_sm2(p, t, D):
    p.k = 1.0
    ground(p)
    te = 3.5 * BEAT
    gag = t > te
    J = fig(p, 540, 1460, 1.0, look=0, acc=("bun",), dress=WHITE, eyes="wide" if gag else "dot", mouth="o" if gag else "smile",
            arms=((-0.9, 1.3), (0.9, -1.3)) if gag else ((-0.3, -0.2), (0.3, 0.2)), lean=0.1 * math.sin(t * 20) if gag else 0)
    nose = (J["hc"][0], J["hc"][1] + 10)
    for i, (x, y, lab) in enumerate(SOURCES):
        u = ss((t - 0.2 - i * 0.3) / 0.3)
        if u <= 0: continue
        p.rrect(x - 90, y - 30, x + 90, y + 30, 14, 4, INK + (int(255 * u),), WHITE + (int(255 * u),))
        p.text((x, y), lab, BOD, 32, INK + (int(255 * u),))
        stinky(p, (x, y + 30 if y < 1100 else y - 30), nose, t + i, alpha=u)

def s_sm3(p, t, D):
    p.k = 1.0 + 0.05 * t / D
    ground(p)
    tg = 1.2
    clear = ss((t - tg) / 0.8)
    J = fig(p, 380, 1460, 1.0, look=1, acc=("bun",), dress=WHITE, eyes="bliss" if clear > 0.5 else "wide", mouth="smile" if clear > 0.5 else "o")
    nose = (J["hc"][0], J["hc"][1] + 10)
    for i, (x, y, lab) in enumerate(SOURCES[:3]):
        stinky(p, (x, y), nose, t + i, alpha=1 - clear)
    u = ss(t / 1.6); wx = lerp(1150, 700, u)
    ph = t * 9 * (1 - u * 0.2)
    wisp(p, wx - 20, 1250, nose[0] + 30, nose[1], t, amp=18, w0=8, grow=ss((t - 0.6) / 0.8))
    fig(p, wx, 1460, 1.0, look=-1, acc=("hat",), mouth="smile", legs=(0.3 * math.sin(ph), -0.3 * math.sin(ph)))
    if clear > 0.6:
        for i in range(3):
            tt = t - tg - 0.6 - i * 0.25
            if tt > 0: heart(p, nose[0] - 30 + i * 30, nose[1] - 90 - tt * 60, 12 * eob(tt / 0.3), GOLD + (int(255 * (1 - ss((tt - 0.9) / 0.4))),), 4)

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    d.text((W / 2, 760), "WISH GRANTED… BUT", font=MON(72, "ExtraBold"), fill=GOLDT + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.3) / 0.35)
    d.text((W / 2, 870), "Which one would you still take?", font=BOD(56), fill=INK + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.8) / 0.35)
    d.line([(W / 2 - 70, 960), (W / 2 + 70, 960)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1030), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")
    d.text((W / 2, 1095), "O-17, Lajpat Nagar-II  ·  R Cube Monad Mall, Noida", font=MON(28, "Medium"), fill=LINE2 + (int(255 * u3),), anchor="mm")

PL = [
    ("bhook", 4, [(0, "Five people got the superpower they wished for…"), (2.5, "…with *one tiny catch.*")]),
    ("fly1", 4, [(0, "Rohan wished he could *fly.*")]),
    ("fly2", 5, [(0, "Wish granted. He can fly anywhere…"), (3, "…but only when he has *diarrhoea.*")]),
    ("fly3", 6, [(0, "Every flight is a race to the *nearest bathroom.*")]),
    ("tp1", 4, [(0, "Arjun wished he could *teleport.*")]),
    ("tp2", 6, [(0, "Wish granted. Anywhere in the world, instantly."), (3, "His clothes *don’t come with him.*")]),
    ("tp3", 4, [(0, "He’s now banned from *six countries.*")]),
    ("st1", 4, [(0, "Vikram wished for *super strength.*")]),
    ("st2", 6, [(0, "Wish granted. He can lift a truck…"), (3, "…but he can’t *turn it off.*")]),
    ("st3", 5, [(0, "Every phone he picks up becomes a *sandwich.*")]),
    ("sp1", 4, [(0, "Kabir wished for *super speed.*")]),
    ("sp2", 4, [(0, "Wish granted. *500 km/h.*")]),
    ("sp3", 6, [(0, "But his brain still runs at normal speed."), (3, "He gets everywhere… and forgets *why he came.*")]),
    ("sm1", 4, [(0, "And Meera wished for *super smell.*")]),
    ("sm2", 6, [(0, "Wish granted. She smells everything from a kilometre away."), (3.5, "*Everything.*")]),
    ("sm3", 6, [(0, "Then someone walked past wearing *Mi Amor Paris…*"), (3, "…the first good thing she’d smelled *in years.*")]),
    ("promo", 5, [(0, "Every superpower comes with a catch."), (3, "This one comes in a *bottle.*")]),
    ("bend", 5, []),
]
L.setup(PL)
L.CARDS["bend"] = c_end
L.SCENES.update(bhook=s_hook, fly1=s_fly1, fly2=s_fly2, fly3=s_fly3, tp1=s_tp1, tp2=s_tp2, tp3=s_tp3, st1=s_st1, st2=s_st2, st3=s_st3,
                sp1=s_sp1, sp2=s_sp2, sp3=s_sp3, sm1=s_sm1, sm2=s_sm2, sm3=s_sm3)
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False
L.POST_SCENE = sketch.post
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        names = sys.argv[2:] or None
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.3, 0.8) if not names or n in names]
        L.stills(ts, "wb")
    else:
        L.run(L.OUT + "wish_but_silent.mp4")
