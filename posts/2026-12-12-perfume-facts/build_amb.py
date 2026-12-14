# Perfume Facts: ambergris ("whale poop perfume"), one topic with re-hooks every few seconds (hand-drawn), 12 Dec 2026
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-09-bouncy-castle")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
import sketch
from build_riya import eout, spring, cam
from build_all import bubble
from story_extra import waves
from build_all import car, poof
sys.path.insert(0, '/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts')
import pf_common as PC

GREY = (150, 146, 138); SEA = (190, 214, 222); STINK = (118, 150, 70)

def whale(p, x, y, s=1.0, flip=1, xray=0.0, t=0, fill=(120, 132, 146)):
    f = flip
    def P(dx, dy): return (x + f * dx * s, y + dy * s)
    body = [P(-260, -60), P(-200, -110), P(120, -110), P(200, -90), P(250, -40), P(250, 30), P(200, 60), P(-40, 70), P(-200, 40), P(-300, 0), P(-360, -10)]
    tail = [P(-360, -10), P(-420, -60), P(-400, 0), P(-430, 50), P(-360, 10)]
    p.poly(tail, fill=fill, col=INK, w=6); p.poly(body, fill=fill, col=INK, w=6)
    p.dot(P(170, -50), 9 * s); p.line([P(160, 40), P(230, 34)], 4)
    p.poly([P(-20, 40), P(30, 40), P(0, 100)], fill=fill, col=INK, w=5)
    if xray > 0:
        a = int(255 * xray)
        p.poly(body, fill=(240, 236, 226, int(200 * xray)), col=INK + (a,), w=6)
        gut = [P(140 - i * 22, -10 + 30 * math.sin(i * 0.9)) for i in range(18)]
        p.line(gut, 14 * s, (214, 160, 150, a))
    return P

def squid(p, x, y, s=1.0, t=0):
    p.poly([(x, y - 140 * s), (x + 50 * s, y - 40 * s), (x + 40 * s, y + 20 * s), (x - 40 * s, y + 20 * s), (x - 50 * s, y - 40 * s)], fill=(236, 200, 196), col=INK, w=6)
    for i in range(8):
        dx = -42 + i * 12
        p.line(p.bez((x + dx * s, y + 20 * s), (x + (dx + 10 * math.sin(t * 3 + i)) * s, y + 90 * s), (x + (dx - 10 * math.sin(t * 3 + i)) * s, y + 160 * s)), 5 * s)
    for sx in (-1, 1): p.circle((x + sx * 18 * s, y - 10 * s), 10 * s, 3, INK, fill=WHITE); p.dot((x + sx * 18 * s, y - 8 * s), 4 * s)

def beak(p, x, y, s=1.0):
    p.poly([(x - 14 * s, y), (x + 14 * s, y), (x + 4 * s, y + 26 * s)], fill=INK, w=0)

def lump(p, x, y, s=1.0, col=GREY, rot=0.0):
    pts = []
    for i in range(14):
        a = i / 14 * 6.283 + rot; r = (100 + 18 * math.sin(i * 2.7) + 10 * math.cos(i * 4.1)) * s
        pts.append((x + r * math.cos(a) * 1.3, y + r * math.sin(a) * 0.8))
    p.poly(pts, fill=col, col=INK, w=6)
    rng = random.Random(3)
    for i in range(6): beak(p, x + rng.uniform(-80, 80) * s, y + rng.uniform(-40, 30) * s, 0.6 * s)

def stamp(p, x, y, txt, t0, t, size=60, col=RED, ang=0):
    if t < t0: return
    sc = lerp(1.6, 1.0, ss((t - t0) / 0.15)); f = MON(size, "ExtraBold"); w = f.getlength(txt) + 60
    p.rrect(x - w / 2 * sc, y - size * 0.8 * sc, x + w / 2 * sc, y + size * 0.8 * sc, 14, 8, col, (255, 255, 255, 40))
    p.text((x, y), txt, lambda s_: MON(s_, "ExtraBold"), size * sc, col)

def money(p, x, y, n, t):
    for i in range(n):
        yy = y - i * 22; p.rrect(x - 70, yy - 18, x + 70, yy + 4, 4, 4, INK, (170, 200, 150)); p.circle((x, yy - 7), 8, 3, INK)

# ---------------- scenes ----------------
def s_cold(p, t, D):
    cam(p, 1.15)
    tb = 2.5 * BEAT
    if t < tb:
        p.rrect(380, 1300, 700, 1460, 8, 6, INK, (120, 40, 50)); p.rrect(350, 1280, 730, 1310, 6, 6, INK, (150, 60, 70))
        lump(p, 540, 1210, 0.9 + 0.02 * math.sin(t * 3))
        v = int(1500000 * eout((t - 0.2) / 1.2))
        p.rrect(620, 1000, 960, 1080, 10, 5, INK, WHITE); p.line([(620, 1040), (600, 1150)], 3)
        p.text((790, 1040), f"${v:,}", lambda s: MON(s, "ExtraBold"), 44, INK)
        for i in range(4):
            a = t * 2 + i * 1.57; sparkle(p, 540 + 220 * math.cos(a), 1180 + 90 * math.sin(a), 14, GOLD, 255, 3)
    else:
        tt = t - tb
        P = whale(p, 640, 1150, 0.95, flip=1, t=t)
        rx, ry = P(-280, 10)
        q = ss(tt / 0.5)
        ang = np.linspace(0.3, 0.3 + 6.6 * q, 40)
        p.line([(rx + 130 * math.cos(a_) + 6 * math.sin(a_ * 5), ry + 90 * math.sin(a_)) for a_ in ang], 7, RED)
        fy = ry + 60 + 420 * eout(max(0, tt - 0.5) / 0.8)
        lump(p, rx + 20, fy, 0.35)
        if tt > 1.4: p.text((rx + 260, fy), "← $1.5M", lambda s_: MON(s_, "ExtraBold"), 40, RED + (int(255 * ss((tt - 1.4) / 0.3)),))

def s_tease(p, t, D):
    cam(p, 1.15)
    ground(p)
    t2 = 3 * BEAT
    p.rrect(420, 1100, 660, 1460, 30, 7, INK, (60, 50, 44)); p.rrect(500, 1040, 580, 1104, 8, 6, INK, (60, 50, 44)); p.rrect(480, 960, 600, 1046, 10, 0, None, GOLD)
    p.rrect(470, 1210, 610, 1330, 10, 4, GOLD, None); p.text((540, 1270), "LUXE", lambda s: MON(s, "ExtraBold"), 36, GOLD)
    if t < t2:
        for i in range(5):
            a = t * 1.5 + i * 1.257; sparkle(p, 540 + 200 * math.cos(a), 1200 + 140 * math.sin(a), 14, GOLD, 255, 3)
    else:
        tt = t - t2; y = lerp(760, 1020, eout(tt / 0.35)) if tt < 0.5 else 1020 + 10 * math.exp(-6 * (tt - 0.5)) * math.sin(30 * tt)
        for sx in (-1, 1):
            p.circle((540 + sx * 70, y), 46, 12, (110, 110, 116))
        p.line([(510, y), (570, y)], 10, (110, 110, 116))

def s_squid(p, t, D):
    cam(p, 1.1)
    p.rrect(40, 760, 1040, 1520, 20, 0, None, SEA + (120,))
    for i in range(8):
        q = (t * 0.4 + i / 8) % 1; p.circle((120 + i * 120, 1500 - 700 * q), 8 + 6 * (i % 3), 3, WHITE + (int(220 * (1 - q)),))
    sq_x = lerp(1200, 760, eout(t / 1.2))
    squid(p, sq_x, 1150, 1.1, t)
    P = whale(p, lerp(-300, 360, eout((t - 1.2) / 1.0)), 1250, 0.95, flip=1, t=t)
    if t > 2.4:
        u = ss((t - 2.4) / 0.3)
        p.text((P(0, 0)[0] - 120, 1440), "(it’s a whale. trust me.)", BOD, 34, LINE2 + (int(255 * u),))

def s_beaks(p, t, D):
    cam(p, 1.2)
    squid(p, 360, 1150, 1.4, t)
    c = (760, 1130); r = 190 * eob(min(1, t / 0.35))
    p.circle(c, r, 7, INK, fill=WHITE); p.line([(450, 1110), (c[0] - r * 0.95, c[1])], 4, LINE2)
    if r > 100:
        k = r / 190
        p.poly([(c[0] - 80 * k, c[1] - 40 * k), (c[0] + 80 * k, c[1] - 40 * k), (c[0] + 20 * k, c[1] + 70 * k)], fill=INK, w=0)
        p.poly([(c[0] - 60 * k, c[1] - 30 * k), (c[0] + 60 * k, c[1] - 30 * k), (c[0] + 14 * k, c[1] + 50 * k)], fill=(60, 50, 44), w=0)
        p.text((c[0], c[1] + 130 * k), "SHARP", lambda s: MON(s, "ExtraBold"), 40 * k, RED)

def s_gut(p, t, D):
    cam(p, 1.0)
    t2 = 3.5 * BEAT
    P = whale(p, 600, 1200, 1.15, flip=1, xray=ss(t / 0.5), t=t)
    for i in range(8):
        q = min(1, max(0, (t - 0.3 - i * 0.12) / 0.8))
        sx, sy = P(240, -20); ex, ey = P(40 - (i % 3) * 14, -6 + (i % 2) * 14)
        if i < 4 and t > 1.0:
            ex, ey = P(260, -80 - i * 40)
        beak(p, lerp(sx, ex, q), lerp(sy, ey, q), 0.8)
    if t > t2:
        g = eout((t - t2) / 1.0)
        bx, by = P(10, 2)
        p.circle((bx, by), 50 * g + 5, 5, INK, fill=(200, 194, 170))
        for i in range(4): beak(p, bx - 20 + i * 12, by - 8 + (i % 2) * 12, 0.5)

def s_vomit(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT + 1.3
    p.text((540, 1080), "WHALE VOMIT", lambda s: MON(s, "ExtraBold"), 110, INK)
    if t > t2:
        q = min(1, (t - t2) / 0.5)
        x0, x1 = 600, 980; xs = np.linspace(x0, x0 + (x1 - x0) * q, 20)
        p.line([(x, 1080 + 10 * math.sin(i * 1.7)) for i, x in enumerate(xs)], 12, RED)
        if t > t2 + 0.5:
            u = ss((t - t2 - 0.5) / 0.4)
            p.text((790, 960), "POOP", BOD, 110, RED + (int(255 * u),))
            p.line([(700, 1010), (790, 1040), (880, 1010)], 5, RED + (int(255 * u),))

def whale_icon(p, x, y, s, fill):
    p.poly([(x - 30 * s, y - 10 * s), (x + 22 * s, y - 12 * s), (x + 30 * s, y), (x + 22 * s, y + 10 * s), (x - 30 * s, y + 6 * s), (x - 44 * s, y - 6 * s), (x - 50 * s, y + 8 * s)], fill=fill, col=INK, w=3)

def s_rare(p, t, D):
    p.k = 1.0
    for i in range(100):
        r, c = divmod(i, 10); x = 140 + c * 88; y = 800 + r * 70
        u = ss((t - i * 0.008) / 0.2)
        if u <= 0: continue
        special = i == 67
        if special and t > 1.4:
            glow = 0.5 + 0.5 * math.sin(t * 6); p.circle((x, y), 46, 0, fill=GOLD + (int(90 + 80 * glow),))
            whale_icon(p, x, y, 0.95 * (1 + 0.1 * glow), GOLD)
        else:
            whale_icon(p, x, y, 0.8 * u, (200, 206, 214))

def s_smell(p, t, D):
    cam(p, 1.1)
    t2 = 3 * BEAT
    p.rrect(40, 1260, 1040, 1520, 10, 0, None, SEA + (140,)); waves(p, 1260, t)
    bob = 12 * math.sin(t * 2.5)
    if t < t2:
        lump(p, 540, 1240 + bob, 0.7, (60, 56, 50))
        for i in range(4):
            q = (t * 0.9 + i * 0.25) % 1; x = 460 + i * 50
            p.line([(x + 14 * math.sin(q * 10 + i), 1150 - 200 * q + k * 12) for k in range(8)], 4, STINK + (int(255 * (1 - q)),))
        p.text((780, 1000), "ew.", BOD, 64 * eob(min(1, max(0, (t - 0.8) / 0.3))), STINK)
    else:
        tt = t - t2; m = ss(tt / 1.4)
        col = tuple(int(lerp(a, b, m)) for a, b in zip((60, 56, 50), (190, 184, 170)))
        lump(p, 540, 1240 + bob, 0.7, col, rot=tt * 0.4)
        yrs = int(1 + 9 * m)
        p.rrect(780, 860, 980, 980, 10, 5, INK, WHITE); p.rrect(780, 860, 980, 896, 10, 0, None, RED); p.text((880, 940), f"YEAR {yrs}", lambda s: MON(s, "Bold"), 34, INK)
        wisp(p, 560, 1160, 600, 860, t, amp=26, w0=9, grow=ss((tt - 0.4) / 1.0))

def boat(p, x, y, t):
    bob = 6 * math.sin(t * 2.4)
    p.poly([(x - 220, y + bob), (x + 240, y + bob), (x + 180, y + 80 + bob), (x - 170, y + 80 + bob)], fill=(214, 190, 150), col=INK, w=6)
    for i in range(6): fig(p, x - 170 + i * 70, y + bob, 0.45, look=1, acc=(("hat",), (), ("hat",), (), (), ("hat",))[i], eyes="wide", mouth="smile")

def s_yemen(p, t, D):
    cam(p, 1.0)
    t2 = 4.5 * BEAT
    p.rrect(40, 1240, 1040, 1520, 10, 0, None, SEA + (140,)); waves(p, 1240, t)
    if t < t2:
        whale(p, 720, 1270, 0.75, flip=-1, t=t, fill=(150, 156, 166))
        boat(p, 300, 1180, t)
        u = eob(min(1, max(0, (t - 1.6) / 0.4)))
        if u > 0: p.rrect(740 - 180 * u, 910 - 50 * u, 740 + 180 * u, 910 + 50 * u, 20, 6, INK, WHITE)
        if u > 0.5: p.text((740, 910), "127 kg", lambda s: MON(s, "ExtraBold"), 60 * u, INK)
    else:
        tt = t - t2
        boat(p, 300, 1180, t)
        money(p, 700, 1220, int(min(10, tt / 0.12)), t)
        money(p, 860, 1220, int(min(8, max(0, tt - 0.3) / 0.12)), t)
        p.text((780, 900), "$1,500,000", lambda s: MON(s, "ExtraBold"), 64 * eob(min(1, tt / 0.3)), (90, 140, 80))

def mini_house(p, x, base, s=1.0):
    p.poly([(x - 110 * s, base - 150 * s), (x, base - 250 * s), (x + 110 * s, base - 150 * s)], fill=(214, 190, 150), col=INK, w=6)
    p.rrect(x - 95 * s, base - 150 * s, x + 95 * s, base, 4, 6, INK, (248, 244, 234))
    p.rrect(x - 25 * s, base - 85 * s, x + 25 * s, base, 4, 5, INK, (180, 140, 100))

def s_rich(p, t, D):
    cam(p, 1.0); ground(p)
    xs = (180, 430, 790)
    for k, t0 in enumerate((0.0, 0.35, 0.7)):
        u = eob(min(1, max(0, (t - t0) / 0.35)))
        if u > 0.02:
            if k == 0: mini_house(p, 180, 1460, u)
            elif k == 1: car(p, 430, 1460, u)
            elif u > 0.5: boat(p, 790, 1400, t)
        poof(p, xs[k], 1360, t0, t, 0.7)
    for i in range(6):
        sparkle(p, 200 + i * 140, 980 + 40 * math.sin(t * 3 + i), 18 * ss((t - 1.0 - i * 0.08) / 0.3), GOLD)

def s_hunt(p, t, D):
    cam(p, 1.2)
    ground(p)
    t2 = 2.5 * BEAT
    J = fig(p, 300, 1460, 1.0, look=1, acc=("hat",), mouth="smile", eyes="dot" if t < t2 else "wide", arms=((-0.3, -0.2), (1.6, -2.6)))
    h = J["hands"][1]; p.line([h, (h[0] + 140, h[1] - 220)], 6); p.circle((h[0] + 160, h[1] - 250), 50, 4, INK)
    for i in range(5): p.line([(h[0] + 115 + i * 12, h[1] - 290), (h[0] + 135 + i * 8, h[1] - 205)], 2, LINE2)
    stamp(p, 690, 1250, "ILLEGAL", t2, t, 70, RED)
    if t > t2 + 0.6: p.text((540, 1560), "Wildlife (Protection) Act, 1972", BOD, 40, INK + (int(255 * ss((t - t2 - 0.6) / 0.3)),))

HEAD = [("Thane", "₹5 crore of ambergris seized"), ("Bengaluru", "4 arrested with ambergris"), ("Ahmedabad", "₹2 crore ambergris seized"), ("Mumbai", "2 held with ‘whale vomit’")]
def s_news(p, t, D):
    p.k = 1.0
    for i, (city, hd) in enumerate(HEAD):
        u = eob(min(1, max(0, (t - 0.2 - i * 0.45) / 0.3)))
        if u <= 0: continue
        x = 540 + (i % 2 * 2 - 1) * 40; y = 860 + i * 160; ang = (i % 2 * 2 - 1) * 0.03
        w = 820; x += (1 - u) * 300 * (1 if i % 2 else -1)
        p.rrect(x - w / 2, y - 62, x + w / 2, y + 62, 4, 4, INK, (248, 246, 238))
        if True:
            p.text((x - 370, y - 26), city.upper(), lambda s: MON(s, "Bold"), 26, RED, anchor="lm")
            p.text((x - 370, y + 18), hd, lambda s: MON(s, "ExtraBold"), 36, INK, anchor="lm")

def s_lab(p, t, D):
    cam(p, 1.15)
    ground(p)
    t2 = 2.5 * BEAT
    fx, fy = 400, 1460
    p.poly([(fx - 40, fy - 300), (fx + 40, fy - 300), (fx + 40, fy - 200), (fx + 130, fy), (fx - 130, fy), (fx - 40, fy - 200)], fill=(230, 240, 236), col=INK, w=6)
    p.poly([(fx - 100, fy - 70), (fx + 100, fy - 70), (fx + 130, fy), (fx - 130, fy)], fill=GOLD + (200,), w=0)
    for i in range(6):
        q = (t * 1.2 + i / 6) % 1; p.circle((fx - 60 + i * 24, fy - 30 - 240 * q), 8, 3, INK + (int(255 * (1 - q)),))
    hx, hy = 760, 1050
    for k, (dx, dy) in enumerate(((0, 0), (90, 52), (90, -52))):
        u = ss((t - 0.4 - k * 0.25) / 0.3)
        if u > 0:
            pts = [(hx + dx + 52 * math.cos(a), hy + dy + 52 * math.sin(a)) for a in np.linspace(0, 6.283, 7)]
            p.line(pts, 6, INK + (int(255 * u),))
    if t > t2:
        u = eob(min(1, (t - t2) / 0.35))
        p.rrect(700, 1460 - 260 * u, 880, 1460, 22, 6, INK, (250, 246, 236)); p.text((790, 1460 - 130 * u), "LAB", lambda s: MON(s, "ExtraBold"), 34 * u, GOLDT)

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    d.text((W / 2, 760), "PERFUME FACTS", font=MON(80, "ExtraBold"), fill=INK + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.3) / 0.35)
    d.text((W / 2, 860), "Next: why you can’t smell your own perfume", font=BOD(46), fill=LINE2 + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.7) / 0.35)
    d.line([(W / 2 - 70, 940), (W / 2 + 70, 940)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1010), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")

PL = [
    ("cold", 5, [(0, "This lump sold for *1.5 million dollars.*"), (2.5, "And it came out of a whale’s *butt.*")]),
    ("tease", 5, [(0, "It’s been in some of the world’s *most expensive perfumes*…"), (3, "…and in India, owning it can get you *arrested.*")]),
    ("squid", 4, [(0, "It starts with *squid beaks* a whale can’t digest.")]),
    ("gut", 6, [(0, "Most get thrown up. But some slip into the gut…"), (3.5, "…so the whale wraps them in a *waxy ball.*")]),
    ("vomit", 6, [(0, "Everyone calls it *whale vomit.*"), (2.5, "But it almost certainly comes out the *other end.* Sorry.")]),
    ("rare", 4, [(0, "And only about *1 in 100* sperm whales ever makes it.")]),
    ("smell", 6, [(0, "Fresh, it smells like… exactly what you think."), (3, "But after years at sea, it turns *sweet and earthy.*")]),
    ("yemen", 7, [(0, "Now here’s where it gets crazy."), (1.5, "Fishermen in war-torn Yemen found *127 kilos* of it inside a dead whale…"), (4.5, "…and sold it for *1.5 million dollars.*")]),
    ("rich", 3, [(0, "They bought *homes, cars and boats.*")]),
    ("send", 4, [(0, "Send this to the friend who’d *definitely* go whale hunting.")]),
    ("hunt", 5, [(0, "But don’t pack your bags."), (2.5, "In India, it’s *illegal.*")]),
    ("news", 5, [(0, "Sperm whales are protected. People here *get arrested* for it.")]),
    ("lab", 4, [(0, "So today, most perfumers use a *lab-made* version.")]),
    ("promo", 6, [(0, "Which means you don’t need a whale to *smell expensive.*"), (3, "You just need the one that’s *yours.*")]),
    ("aend", 4, []),
]
L.setup(PL)
L.CARDS["aend"] = c_end
L.SCENES.update(cold=s_cold, tease=s_tease, squid=s_squid, beaks=s_beaks, gut=s_gut, vomit=s_vomit, rare=s_rare, smell=s_smell,
                yemen=s_yemen, rich=s_rich, hunt=s_hunt, send=lambda p, t, D: PC.send_scene(p, t, D, 'future whale hunter'), news=s_news, lab=s_lab)
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False
L.POST_SCENE = sketch.post
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        names = sys.argv[2:] or None
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.3, 0.85) if not names or n in names]
        L.stills(ts, "am")
    else:
        L.run(L.OUT + "perfume_facts_ep1_v2_silent.mp4")
