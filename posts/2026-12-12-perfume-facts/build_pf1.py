# Perfume Facts, Episode 1 (hand-drawn), 12 Dec 2026
import sys, math, random
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-11-wish-granted")
import numpy as np
from PIL import Image, ImageDraw
import story_lib as L
from story_lib import *
import sketch
from build_riya import eout, cam
from build_all import bubble, walk

def searchbar(p, t, q, y=1060, random_tag=False):
    p.k = 1.0
    if random_tag:
        u = eob(min(1, t / 0.3)); p.rrect(540 - 220 * u, 820 - 40 * u, 540 + 220 * u, 820 + 40 * u, 40 * u, 5, RED, (255, 255, 255, 200))
        if u > 0.6: p.text((540, 820), "RANDOM QUESTION", lambda s: MON(s, "ExtraBold"), 38 * u, RED)
    t0 = 0.45 if random_tag else 0.15
    u = eout((t - (t0 - 0.15)) / 0.3)
    p.rrect(90, y - 70, 990, y + 70, 70, 6, INK, WHITE)
    p.circle((165, y - 6), 22, 6, INK); p.line([(181, y + 10), (203, y + 32)], 7)
    n = int(max(0, min(len(q), (t - t0) / 0.045)))
    shown = q[:n]
    f = MON(44, "SemiBold"); maxw = 700
    lines = [shown] if f.getlength(shown) <= maxw else None
    if lines is None:
        words = shown.split(" "); lines = [""]
        for w in words:
            if f.getlength((lines[-1] + " " + w).strip()) > maxw: lines.append(w)
            else: lines[-1] = (lines[-1] + " " + w).strip()
    for i, ln in enumerate(lines[-2:]):
        p.text((235, y - (22 if len(lines) > 1 else 0) + i * 48), ln, SEMI_, 44, INK, anchor="lm")
    if n >= len(q) and (t * 2) % 1 < 0.5 or n < len(q):
        last = lines[-1]; cx = 235 + f.getlength(last) + 6
        cy = y - (22 if len(lines) > 1 else 0) + (min(len(lines), 2) - 1) * 48
        p.line([(cx, cy - 22), (cx, cy + 22)], 4, GOLD)
    if n >= len(q):
        uu = ss((t - t0 - len(q) * 0.045 - 0.1) / 0.3)
        for i in range(3):
            yy = y + 130 + i * 70; a = int(160 * uu)
            p.rrect(130, yy - 20, 950, yy + 20, 20, 0, None, (226, 220, 208, a))
SEMI_ = lambda s: MON(s, "SemiBold")

def title_card(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    lg = L.spr("logo_gold.png", 160); l2 = lg.copy(); l2.putalpha(lg.getchannel("A").point(lambda v: int(v * u)))
    img.paste(l2, ((W - lg.width) // 2, 650), l2)
    u2 = eob(min(1, max(0, (t - 0.25) / 0.4)))
    f = MON(max(8, int(96 * u2)), "ExtraBold")
    d.text((W / 2, 920), "PERFUME FACTS", font=f, fill=INK + (int(255 * min(1, u2)),), anchor="mm")
    u3 = ss((t - 0.7) / 0.3)
    d.rounded_rectangle([W / 2 - 150, 990, W / 2 + 150, 1060], 35, fill=GOLD + (int(255 * u3),))
    d.text((W / 2, 1025), "EPISODE 1", font=MON(36, "Bold"), fill=INK + (int(255 * u3),), anchor="mm")

def q1(p, t, D): searchbar(p, t, "Why can't I smell my own perfume?")
def q2(p, t, D): searchbar(p, t, "Do coffee beans reset your nose?")
def q3(p, t, D): searchbar(p, t, "EDP vs EDT: what's the difference?")
def rq(p, t, D): searchbar(p, t, "What does the moon smell like?", y=1080, random_tag=True)

def mute_icon(p, x, y, u, s=1.0):
    if u <= 0: return
    sc = eob(min(1, u)) * s
    p.circle((x, y), 70 * sc, 5, INK, fill=WHITE)
    p.poly([(x - 34 * sc, y - 14 * sc), (x - 14 * sc, y - 14 * sc), (x + 8 * sc, y - 34 * sc), (x + 8 * sc, y + 34 * sc), (x - 14 * sc, y + 14 * sc), (x - 34 * sc, y + 14 * sc)], fill=INK, w=0)
    p.line([(x + 20 * sc, y - 18 * sc), (x + 44 * sc, y + 18 * sc)], 6, RED); p.line([(x + 44 * sc, y - 18 * sc), (x + 20 * sc, y + 18 * sc)], 6, RED)

def a1(p, t, D):
    cam(p, 1.25)
    ground(p)
    J = fig(p, 440, 1460, 1.0, look=1, acc=("bun",), dress=WHITE, eyes="dot", mouth=None)
    wisp(p, 470, 1260, 860, 1200, t, amp=26, w0=9)
    wisp(p, 440, 1180, 520, 980, t + 1, amp=18, w0=6)
    hc = J["hc"]; mute_icon(p, hc[0] - 10, hc[1] - 150, ss((t - 0.8) / 0.3), 0.8)
    t2 = 3 * BEAT
    for i, x in enumerate((760, 880)):
        turned = t > t2 + i * 0.25
        fig(p, x, 1460, 0.9, look=-1 if turned else 0.5, acc=(("hat",), ("bob",))[i], dress=WHITE if i else None, eyes="bliss" if turned else "dot", mouth="smile" if turned else None)

def a1b(p, t, D):
    cam(p, 1.25)
    ground(p)
    sprays = int(min(6, t / 0.4))
    J = fig(p, 420, 1460, 1.0, look=1, acc=("bun",), dress=WHITE, mouth="smile", arms=((-0.3, -0.2), (1.2, -2.2)))
    h = J["hands"][1]; p.rrect(h[0] - 14, h[1] - 50, h[0] + 14, h[1] + 6, 6, 4, INK, WHITE); p.dot((h[0], h[1] - 58), 7, GOLD)
    for k in range(sprays):
        q = (t - k * 0.4); rng = random.Random(k)
        for i in range(10):
            d = min(1, q / 0.5) * rng.uniform(40, 160); a = rng.uniform(-2.4, -0.9)
            p.dot((h[0] + d * math.cos(a) + 20, h[1] - 60 + d * math.sin(a) * 0.7), 4, GOLD + (int(220 * max(0.2, 1 - q / 1.5)),))
    p.text((h[0] + 120, h[1] - 140), f"×{max(1, sprays)}", lambda s: MON(s, "ExtraBold"), 50, GOLDT)
    for i, x in enumerate((760, 900)):
        q = max(0, t - 1.2 - i * 0.3); faint = eout(q / 0.4)
        fig(p, x, 1460, 0.9, look=-1, acc=(("hat",), ("bob",))[i], dress=WHITE if i else None, eyes="wide" if faint > 0.3 else "dot", mouth="o",
            lean=-0.25 * faint, arms=((-0.6, -2.4 * faint - 0.2), (0.3, 0.2)))
        if faint > 0.3:
            for k in range(3): p.line([(x - 60 + k * 20, 1060 - 10 * k), (x - 40 + k * 20, 1040 - 10 * k)], 3, (118, 150, 70))

def a2(p, t, D):
    cam(p, 1.2)
    ground(p)
    t2 = 4 * BEAT
    p.rrect(170, 1180, 420, 1460, 20, 6, INK, (236, 228, 212)); p.rrect(150, 1150, 440, 1190, 10, 6, INK, (200, 190, 170))
    rng = random.Random(4)
    for i in range(14):
        x = rng.uniform(200, 390); y = rng.uniform(1220, 1430)
        p.circle((x, y), 15, 0, fill=(110, 70, 40)); p.line([(x - 6, y - 8), (x + 6, y + 8)], 3, (200, 170, 130))
    if t > 0.8:
        sc = lerp(1.5, 1.0, ss((t - 0.8) / 0.15))
        p.line([(180, 1170 - 20 * sc), (430, 1460 + 0)], 14 * sc, RED + (230,)); p.line([(430, 1170 - 20 * sc), (180, 1460)], 14 * sc, RED + (230,))
    if t < t2:
        fig(p, 700, 1460, 1.0, look=-1, acc=("hat",), eyes="dot", mouth="o")
    else:
        sn = ss((t - t2) / 0.4)
        J = fig(p, 700, 1460, 1.0, look=-1, acc=("hat",), eyes="bliss" if sn > 0.6 else "dot", mouth="smile" if sn > 0.6 else None,
                lean=-0.15 * sn, arms=((lerp(-0.3, -1.6, sn), lerp(-0.2, -3.0, sn)), (0.3, 0.2)))

def gauge_bottle(p, x, base, frac, label, t):
    h = 300
    p.rrect(x - 90, base - h, x + 90, base, 26, 7, INK, WHITE)
    lvl = (h - 20) * frac
    p.rrect(x - 80, base - 10 - lvl, x + 80, base - 10, 18, 0, None, GOLD + (220,))
    p.rrect(x - 32, base - h - 40, x + 32, base - h + 4, 6, 6, INK, WHITE); p.rrect(x - 48, base - h - 110, x + 48, base - h - 36, 10, 0, None, INK)
    p.text((x, base + 50), label, lambda s: MON(s, "ExtraBold"), 52, INK)

def a3(p, t, D):
    cam(p, 1.0)
    ground(p, 1460, 120, 960)
    t2 = 2 * BEAT
    f1 = 0.15 * eout((t - t2) / 0.8); f2 = 0.20 * eout((t - t2 - 0.4) / 0.8)
    gauge_bottle(p, 330, 1380, f1 * 3.2, "EDT", t); gauge_bottle(p, 750, 1380, f2 * 3.2, "EDP", t)
    if t > t2 + 0.6: p.text((330, 925), "5–15%", lambda s: MON(s, "Bold"), 44, GOLDT)
    if t > t2 + 1.0: p.text((750, 925), "15–20%", lambda s: MON(s, "Bold"), 44, GOLDT)

def moon_surface(p):
    p.line(p.bez((40, 1460), (300, 1400), (700, 1420), (1040, 1450)), 6)
    for (x, r) in ((200, 40), (520, 26), (820, 50)): p.line([(x + r * math.cos(a), 1440 + 0.3 * r * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], 4, LINE2)
    rng = random.Random(9)
    for i in range(18): p.dot((rng.uniform(60, 1020), rng.uniform(780, 1100)), rng.uniform(2, 4), LINE2 + (160,))
    p.circle((880, 860), 50, 5, INK, fill=(214, 230, 232)); p.line([(850, 860), (880, 840), (900, 870)], 4, (120, 160, 120))

def ra(p, t, D):
    cam(p, 1.15)
    moon_surface(p)
    t2 = 3.5 * BEAT
    if t < t2:
        J = fig(p, 480, 1430, 1.0, look=1, eyes="bliss" if 0.9 < t < 2.0 else "wide", mouth="o", lean=0.15, arms=((-0.3, -0.2), (1.2, -2.3)))
        hc, R = J["hc"], J["R"]; p.circle(hc, R + 20, 6, INK, fill=(255, 255, 255, 120))
        h = J["hands"][1]
        for i in range(4):
            q = (t * 0.8 + i * 0.25) % 1; p.circle((h[0] + 20 + 30 * q, h[1] - 30 - 120 * q), 14 + 20 * q, 3, LINE2 + (int(200 * (1 - q)),))
        p.line([(560, 1430), (560, 1220)], 5); p.poly([(560, 1220), (660, 1240), (560, 1270)], fill=GOLD, col=INK, w=4)
    else:
        tt = t - t2
        p.rrect(420, 1080, 660, 1440, 30, 7, INK, (60, 60, 70))
        p.rrect(470, 1180, 610, 1300, 10, 4, GOLD, None); p.text((540, 1240), "MOON", lambda s: MON(s, "ExtraBold"), 40, GOLD)
        p.rrect(500, 1020, 580, 1084, 8, 6, INK, (60, 60, 70))
        if tt > 0.3:
            sc = lerp(1.6, 1.0, ss((tt - 0.3) / 0.15))
            p.rrect(540 - 200 * sc, 1220 - 50 * sc, 540 + 200 * sc, 1220 + 50 * sc, 12, 7, RED, (255, 255, 255, 60))
            p.text((540, 1220), "CANCELLED", lambda s: MON(s, "ExtraBold"), 52 * sc, RED)

def c_end(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.35)
    d.text((W / 2, 780), "PERFUME FACTS", font=MON(80, "ExtraBold"), fill=INK + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.3) / 0.35)
    d.rounded_rectangle([W / 2 - 230, 850, W / 2 + 230, 920], 35, fill=GOLD + (int(255 * u2),))
    d.text((W / 2, 885), "EPISODE 2 TOMORROW", font=MON(34, "Bold"), fill=INK + (int(255 * u2),), anchor="mm")
    u3 = ss((t - 0.8) / 0.35)
    d.text((W / 2, 1000), "Got a perfume question? Drop it below.", font=BOD(46), fill=LINE2 + (int(255 * u3),), anchor="mm")
    d.line([(W / 2 - 70, 1070), (W / 2 + 70, 1070)], fill=GOLD + (int(255 * u3),), width=3)
    d.text((W / 2, 1140), "Comment SCENT for the quiz", font=MON(42, "SemiBold"), fill=INK + (int(255 * u3),), anchor="mm")

PL = [
    ("title", 3, []),
    ("q1", 4, []),
    ("a1", 6, [(0, "It’s called *olfactory adaptation.*"), (3, "Your brain mutes smells that don’t change. Everyone else can still smell it.")]),
    ("a1b", 4, [(0, "So please… don’t spray *six more times.*")]),
    ("q2", 4, []),
    ("a2", 6, [(0, "Nope. In a Beloit College study, coffee beans did no better than lemon or *plain air.*"), (4, "Sniff your own sleeve instead.")]),
    ("q3", 4, []),
    ("a3", 6, [(0, "It’s all about the *oil.*"), (2, "EDT is about 5 to 15% perfume oil. EDP is about 15 to 20%.")]),
    ("rq", 4, []),
    ("ra", 6, [(0, "Apollo astronauts said moon dust smells like *spent gunpowder.*"), (3.5, "So no… we won’t be launching a *moon perfume.*")]),
    ("pfend", 5, []),
]
L.setup(PL)
L.CARDS["title"] = title_card; L.CARDS["pfend"] = c_end
L.SCENES.update(q1=q1, q2=q2, q3=q3, rq=rq, a1=a1, a1b=a1b, a2=a2, a3=a3, ra=ra)
L.POST_SCENE = sketch.post
L.OUT = "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts/"

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mid":
        ts = [round((s + b * f) * BEAT, 2) for s, (n, b, _) in zip(L.STARTS, L.PL) for f in (0.35, 0.85)]
        L.stills(ts, "pf")
    else:
        L.run(L.OUT + "perfume_facts_ep1_silent.mp4")
