# Perfume Facts Ep 8: musk, the deer with fangs
import sys
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
from pf2 import *

FUR = (160, 118, 78); SNOW = (250, 250, 252); ROCK = (150, 150, 160); PINK = (236, 150, 150)

def ell(cx, cy, rx, ry, n=30, rot=0):
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s_, cy + rx * math.cos(a) * s_ + ry * math.sin(a) * c) for a in np.linspace(0, 6.283, n)]

def deer(p, x, base, s=1.0, pod=0.0, t=0, fang=True):
    by = base - 210 * s
    for dx, ph in ((-120, 0), (-80, 1.5), (90, 0.7), (130, 2.2)):
        p.line([(x + dx * s, by + 30 * s), (x + dx * s + 6 * s * math.sin(ph), base)], 12 * s)
    p.poly(ell(x, by, 175 * s, 78 * s), fill=FUR, col=INK, w=6)
    p.poly([(x + 110 * s, by - 50 * s), (x + 170 * s, by - 110 * s), (x + 225 * s, by - 80 * s), (x + 165 * s, by + 25 * s)], fill=FUR, col=INK, w=6)
    hx, hy = x + 215 * s, by - 105 * s
    for e in (-1, 1): p.poly(ell(hx - 18 * s + e * 14 * s, hy - 52 * s, 13 * s, 34 * s, 16, e * 0.35), fill=FUR, col=INK, w=5)
    p.poly(ell(hx, hy, 48 * s, 38 * s), fill=FUR, col=INK, w=6)
    p.poly([(hx + 25 * s, hy - 20 * s), (hx + 95 * s, hy + 12 * s), (hx + 80 * s, hy + 36 * s), (hx + 20 * s, hy + 30 * s)], fill=FUR, col=INK, w=6)
    p.dot((hx + 92 * s, hy + 18 * s), 7 * s); p.dot((hx + 10 * s, hy - 6 * s), 6 * s)
    if fang:
        a = (hx + 62 * s, hy + 32 * s); b = (hx + 52 * s, hy + 92 * s)
        p.line([a, b], 12 * s, INK); p.line([a, b], 6 * s, WHITE)
    if pod > 0:
        pc = (x + 50 * s, by + 70 * s)
        g = 0.75 + 0.25 * math.sin(t * 5)
        p.circle(pc, 60 * s * g * pod, 0, fill=GOLD + (70,)); p.circle(pc, 26 * s * pod, 4, INK, fill=GOLD)
    return (hx, hy)

def mountains(p, snow=True):
    for x0, x1, top in ((-60, 600, 780), (380, 1140, 700), (150, 800, 960)):
        mx = (x0 + x1) / 2
        p.poly([(x0, 1460), (mx, top), (x1, 1460)], fill=ROCK, col=INK, w=6)
        if snow:
            k = 0.28
            p.poly([(mx - (mx - x0) * k, top + (1460 - top) * k), (mx, top), (mx + (x1 - mx) * k, top + (1460 - top) * k),
                    (mx + 20, top + (1460 - top) * k - 30), (mx - 30, top + (1460 - top) * k + 10)], fill=SNOW, col=INK, w=5)

def s_hook(p, t, D):
    cam(p, 1.08)
    t2 = 2.5 * BEAT
    if t < t2:
        label_bottle(p, 540, 1450, 460, "MUSK", cap=GOLD, fill=(244, 232, 210))
        for i in range(3): wisp(p, 480 + i * 60, 1000, 440 + i * 90, 780, t, amp=16, w0=7, col=GOLDT, grow=ss(t / 0.6), phase=i)
    else:
        u = eob(min(1, (t - t2) / 0.45))
        ground(p); deer(p, 470, 1460, 1.15 * u + 0.01, t=t)

def s_pod(p, t, D):
    cam(p, 1.05); ground(p)
    deer(p, 440, 1460, 1.2, pod=ss((t - 0.6) / 0.4), t=t)
    if t > 1.0:
        for i in range(3): wisp(p, 470 + i * 35, 1430, 430 + i * 70, 1240, t, amp=12, w0=6, col=GOLDT, grow=ss((t - 1.0) / 0.6), phase=i)
    if t > 1.6: p.text((540, 1570), "the musk pod", BOD, 50, GOLDT + (int(255 * ss((t - 1.6) / 0.3)),))

def s_name(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    if t < t2:
        u = eob(min(1, t / 0.4))
        p.rrect(540 - 300 * u, 1000 - 150 * u, 540 + 300 * u, 1000 + 150 * u, 20, 6, INK, (240, 222, 180))
        if u > 0.7:
            p.text((540, 970), "muska", BOD, 120, GOLDT)
            p.text((540, 1090), "SANSKRIT", F("SemiBold"), 34, LINE2)
    else:
        u = eob(min(1, (t - t2) / 0.35))
        p.circle((540, 1100), 190 * u + 1, 7, INK, fill=PAPER)
        if u > 0.6:
            for e in (-1, 1):
                p.circle((540 + e * 65, 1060), 22, 4, INK, fill=WHITE); p.dot((540 + e * 65, 1064), 8)
                p.circle((540 + e * 110, 1150), 34, 0, fill=PINK + (170,))
            p.circle((540, 1185), 16, 5)
            p.poly([(700, 960), (716, 1010), (684, 1010)], fill=(150, 200, 236), col=INK, w=3)

def s_fangs(p, t, D):
    p.k = 1.0
    deer(p, 120, 1880, 2.0, t=t)
    if t > 1.2:
        u = ss((t - 1.2) / 0.3)
        ax, ay = 800, 760
        p.line([(ax, ay + 120), (ax, ay), (ax - 60, ay - 70)], 9, LINE2 + (int(255 * u),)); p.line([(ax, ay + 40), (ax + 70, ay - 30)], 9, LINE2 + (int(255 * u),))
        p.line([(ax - 50, ay - 30), (ax - 100, ay - 60)], 9, LINE2 + (int(255 * u),))
        if t > 1.6:
            v = ss((t - 1.6) / 0.25)
            p.line([(ax - 120, ay - 110), (ax - 120 + 240 * v, ay - 110 + 260 * v)], 14, RED)
            p.line([(ax + 120, ay - 110), (ax + 120 - 240 * v, ay - 110 + 260 * v)], 14, RED)

def s_himalaya(p, t, D):
    p.k = 1.0 + 0.03 * t
    mountains(p)
    cloud(p, 160 + 20 * t, 1000, 0.6, (240, 240, 244)); cloud(p, 940 - 15 * t, 900, 0.55, (240, 240, 244))
    deer(p, 640, 1460, 0.55, t=t)
    if t > 1.2: p.text((540, 1560), "HIMALAYAS", F("ExtraBold"), 56 * ss((t - 1.2) / 0.3), INK)

def s_hunt(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 2.5 * BEAT
    deer(p, 420, 1460, 1.1, pod=1.0, t=t)
    if t < t2:
        for i in range(3):
            u = eob(min(1, (t - 0.3 - i * 0.2) / 0.3))
            if u > 0: p.text((300 + i * 240, 850), "$", F("ExtraBold"), 120 * u, GOLDT)
    else:
        u = ss((t - t2) / 0.15); sc = lerp(1.6, 1.0, u)
        p.rrect(540 - 250 * sc, 780 - 70 * sc, 540 + 250 * sc, 780 + 70 * sc, 16, 9, RED, (255, 255, 255, 60))
        p.text((540, 780), "ENDANGERED", F("ExtraBold"), 66 * sc, RED)

def flask(p, x, by, t, s=1.0):
    p.poly([(x - 40 * s, by - 380 * s), (x + 40 * s, by - 380 * s), (x + 40 * s, by - 250 * s), (x + 170 * s, by), (x - 170 * s, by), (x - 40 * s, by - 250 * s)], fill=(250, 248, 240), col=INK, w=7)
    p.poly([(x - 120 * s, by - 90 * s), (x + 120 * s, by - 90 * s), (x + 160 * s, by - 10 * s), (x - 160 * s, by - 10 * s)], fill=(236, 214, 170, 230), w=0)
    for i in range(6):
        q = (t * 0.7 + i / 6) % 1
        p.circle((x + 60 * s * math.sin(i * 2.3), by - 40 * s - q * 300 * s), 12 * s * (1 - q) + 3, 3, INK)

def s_lab(p, t, D):
    p.k = 1.0
    flask(p, 540, 1460, t, 1.2)
    for i in range(4): sparkle(p, 300 + i * 160, 960 - 40 * (i % 2), 18 * ss((t - 0.5 - i * 0.12) / 0.3), GOLD)
    if t > 1.2: p.text((540, 1570), "lab made musk", BOD, 50, GOLDT + (int(255 * ss((t - 1.2) / 0.3)),))

def s_anos(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 2.5 * BEAT
    if t < t2:
        fig(p, 540, 1460, 1.3, eyes="wide", mouth="o", arms=((-2.4, -2.9), (2.4, 2.9)))
        p.text((540, 880), "!", F("ExtraBold"), 120 * eob(min(1, t / 0.3)), RED)
    else:
        tt = t - t2
        label_bottle(p, 540, 1440, 230, "MUSK", cap=GOLD, fill=(244, 232, 210))
        fig(p, 240, 1460, 1.1, look=1, eyes="dot", mouth=None)
        fig(p, 840, 1460, 1.1, look=-1, eyes="bliss", mouth="smile")
        g = ss(tt / 0.6)
        for i in range(2):
            wisp(p, 560, 1210, 790, 1110 - i * 30, tt, amp=14, w0=6, col=GOLDT, grow=g, phase=i)
            wisp(p, 520, 1210, 330, 1110 - i * 30, tt, amp=14, w0=6, col=GOLDT, grow=g * 0.55, alpha=0.5, phase=i + 2)
        if tt > 0.8: p.text((240, 1000), "?", F("ExtraBold"), 90 * eob(min(1, (tt - 0.8) / 0.3)), INK)

def s_soft(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    mountains(p)
    deer(p, 480, 1460, 0.9, t=t, fang=True)
    if t > t2:
        q = ((t - t2) % 1.4) / 1.4; heart(p, 700, 1020 - 60 * q, 26, RED + (int(255 * (1 - q)),), 4)

PL = [
    ("hook", 5, [(0, "The most famous note in perfume…"), (2.5, "…used to come from a *deer.*")]),
    ("pod", 5, [(0, "It came from a tiny pod on the belly of the male *musk deer.*")]),
    ("name", 5, [(0, "The word *musk* comes from Sanskrit…"), (2.5, "…and it means *testicle.*")]),
    ("fangs", 4, [(0, "Oh, and these deer have *fangs.* No antlers.")]),
    ("himalaya", 4, [(0, "They live high up in the *Himalayas.*")]),
    ("hunt", 6, [(0, "Musk became so *prized*…"), (2.5, "…that musk deer became *endangered.*")]),
    ("lab", 4, [(0, "So perfumers recreated musk in the *lab.*")]),
    ("anos", 6, [(0, "Now here’s the wild part."), (2.5, "Some people *can’t smell* certain musks at all.")]),
    ("send", 4, [(0, "Send this to the friend who smells like a *warm hug.*")]),
    ("soft", 5, [(0, "Today, no deer is needed…"), (2.5, "…for that soft, *skin like* warmth.")]),
    ("promo", 5, [(0, "Love that soft, clean *skin scent?*"), (2.5, "Find yours with the *quiz.*")]),
    ("aend", 5, []),
]
SC = dict(hook=s_hook, pod=s_pod, name=s_name, fangs=s_fangs, himalaya=s_himalaya, hunt=s_hunt, lab=s_lab, anos=s_anos, soft=s_soft,
          send=lambda p, t, D: PC.send_scene(p, t, D, "the musk friend"))
ENDLINE = "Next: the flower that blooms for one day"
finish(PL, SC, ENDLINE, "build_ep8.py", "e8")
if __name__ == "__main__":
    main(PL, "e8", "perfume_facts_ep8_silent.mp4")
