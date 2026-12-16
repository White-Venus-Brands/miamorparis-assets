# Perfume Facts Ep 9: vanilla, the one day flower
import sys
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
from pf2 import *

PETAL = (244, 232, 170); LIP = (236, 200, 110); STEM = (90, 140, 80); BEAN = (70, 44, 28); WILT = (196, 186, 160)

def ell(cx, cy, rx, ry, n=24, rot=0):
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s_, cy + rx * math.cos(a) * s_ + ry * math.sin(a) * c) for a in np.linspace(0, 6.283, n)]

def orchid(p, x, y, s=1.0, op=1.0, wilt=0.0):
    col = tuple(int(lerp(a, b, wilt)) for a, b in zip(PETAL, WILT))
    L = (40 + 80 * op) * s
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5 + wilt * 0.5 * (1 if k < 3 else -1)
        cx, cy = x + L * 0.55 * math.cos(a), y + L * 0.55 * math.sin(a) + wilt * 40 * s
        p.poly(ell(cx, cy, L * 0.55, 26 * s, 20, a), fill=col, col=INK, w=5)
    p.poly(ell(x, y + 8 * s, 34 * s, 40 * s, 20), fill=tuple(int(lerp(a, b, wilt)) for a, b in zip(LIP, WILT)), col=INK, w=5)

def vine(p, x, y0, y1, t=0):
    pts = [(x + 30 * math.sin(i * 0.5 + t * 0.6), lerp(y0, y1, i / 20)) for i in range(21)]
    p.line(pts, 10, STEM)
    for i in (5, 11, 17):
        q = pts[i]; e = 1 if i % 2 else -1
        p.poly(ell(q[0] + e * 60, q[1], 60, 24, 18, e * 0.4), fill=(120, 170, 100), col=INK, w=4)

def bean(p, x, y, s=1.0, a=255):
    pts = p.bez((x, y), (x + 30 * s, y + 110 * s), (x + 4 * s, y + 230 * s))
    p.line(pts, 34 * s, INK + (a,)); p.line(pts, 24 * s, BEAN + (a,))

def bee(p, x, y, t, s=1.0):
    f = math.sin(t * 40) * 0.4
    for e in (-1, 1): p.poly(ell(x + e * 10 * s, y - 24 * s, 16 * s, 24 * s * (1 + f), 14, e * 0.5), fill=(255, 255, 255, 190), col=INK, w=3)
    p.poly(ell(x, y, 34 * s, 22 * s), fill=(244, 200, 60), col=INK, w=4)
    for k in (-1, 1): p.line([(x + k * 10 * s, y - 18 * s), (x + k * 10 * s, y + 18 * s)], 6 * s)

def hand(p, x, y, s=1.0):
    p.poly(ell(x, y, 60 * s, 70 * s), fill=(232, 190, 160), col=INK, w=5)
    for k in range(4): p.line([(x - 45 * s + k * 30 * s, y - 50 * s), (x - 50 * s + k * 32 * s, y - 120 * s)], 22 * s, INK)
    for k in range(4): p.line([(x - 45 * s + k * 30 * s, y - 50 * s), (x - 50 * s + k * 32 * s, y - 120 * s)], 14 * s, (232, 190, 160))
    p.line([(x + 55 * s, y), (x + 110 * s, y - 50 * s)], 24 * s, INK); p.line([(x + 55 * s, y), (x + 110 * s, y - 50 * s)], 16 * s, (232, 190, 160))

def s_hook(p, t, D):
    cam(p, 1.08)
    t2 = 2.5 * BEAT
    if t < t2:
        orchid(p, 540, 1150, 1.6, op=ss(t / 0.7))
        calendar(p, 820, 840, "1 DAY", 0.8)
    else:
        orchid(p, 540, 1150, 1.6, op=1.0, wilt=ss((t - t2) / 0.8))
        if t > t2 + 0.6:
            bean(p, 300, 1100, 1.0, 120)
            v = ss((t - t2 - 0.6) / 0.25)
            p.line([(240, 1110), (240 + 130 * v, 1110 + 200 * v)], 12, RED); p.line([(370, 1110), (370 - 130 * v, 1110 + 200 * v)], 12, RED)

def s_orchid(p, t, D):
    p.k = 1.0
    vine(p, 540, 760, 1560, t)
    orchid(p, 640, 960, 0.9, op=ss(t / 0.5)); orchid(p, 430, 1230, 0.8, op=ss((t - 0.2) / 0.5))
    bean(p, 590, 1300, 0.9, int(255 * ss((t - 0.7) / 0.3))); bean(p, 630, 1320, 0.8, int(255 * ss((t - 0.8) / 0.3)))
    if t > 1.2: p.text((780, 1480), "orchid", BOD, 56, GOLDT + (int(255 * ss((t - 1.2) / 0.3)),))

def s_bees(p, t, D):
    p.k = 1.0
    orchid(p, 540, 1150, 1.5)
    for i in range(3):
        a = t * 1.8 + i * 2.1
        bee(p, 540 + 280 * math.cos(a), 1150 + 180 * math.sin(a * 1.3), t, 1.2)
    if t > 1.0: p.text((540, 1560), "MEXICO", F("ExtraBold"), 56 * ss((t - 1.0) / 0.3), INK)

def ship(p, x, y, t):
    yy = y + 8 * math.sin(t * 3)
    p.poly([(x - 170, yy), (x + 170, yy), (x + 120, yy + 70), (x - 120, yy + 70)], fill=(150, 100, 60), col=INK, w=6)
    p.line([(x, yy), (x, yy - 260)], 7)
    p.poly([(x + 10, yy - 250), (x + 150, yy - 60), (x + 10, yy - 60)], fill=WHITE, col=INK, w=5)
    p.poly([(x - 10, yy - 230), (x - 130, yy - 60), (x - 10, yy - 60)], fill=WHITE, col=INK, w=5)

def s_travel(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    if t < t2:
        for i in range(4):
            y = 1400 + i * 40; p.line([(80 + 30 * math.sin(t * 2 + i), y), (1000, y + 4)], 5, (120, 150, 200, 200))
        ship(p, lerp(260, 820, ss(t / t2)), 1390, t)
    else:
        vine(p, 540, 760, 1560, t)
        orchid(p, 640, 960, 0.9); orchid(p, 430, 1230, 0.8)
        if t > t2 + 0.5: p.text((800, 1300), "?", F("ExtraBold"), 130 * eob(min(1, (t - t2 - 0.5) / 0.3)), INK)

def s_years(p, t, D):
    p.k = 1.0
    yr = int(lerp(1820, 1840, ss(t / 2.2)))
    calendar(p, 540, 1150, str(yr), 1.6)
    fig(p, 220, 1560, 0.8, eyes="dot", arms=((-1.0, -2.6), (1.0, 2.6)))
    fig(p, 860, 1560, 0.8, look=-1, eyes="dot", arms=((-1.0, -2.6), (1.0, 2.6)))
    for x in (220, 860): p.text((x, 1290), "?", F("ExtraBold"), 70, INK)

def s_boy(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 2.5 * BEAT
    if t < t2:
        calendar(p, 820, 820, "1841", 0.75)
        vine(p, 300, 900, 1460, t)
        orchid(p, 380, 1080, 0.8)
        fig(p, 640, 1460, 0.75, look=-1, eyes="dot", mouth="smile")
        p.text((540, 1570), "Réunion", BOD, 52, GOLDT + (int(255 * ss((t - 0.5) / 0.3)),))
    else:
        tt = t - t2
        p.k = 1.0
        orchid(p, 540, 1100, 2.0)
        u = ss(tt / 0.5)
        p.line([(900, 1400), (lerp(900, 580, u), lerp(1400, 1130, u))], 8, (170, 130, 80))
        v = ss((tt - 0.6) / 0.4)
        p.circle((lerp(820, 600, v), lerp(1300, 1150, v)), 44, 6, INK, fill=(232, 190, 160))
        for i in range(4): sparkle(p, 400 + i * 100, 860 - 30 * (i % 2), 16 * ss((tt - 1.0 - i * 0.1) / 0.3), GOLD)

def s_hand(p, t, D):
    p.k = 1.0
    hx = lerp(120, 960, ss(t / 3.0))
    for i in range(5):
        x = 150 + i * 195
        if hx > x + 40: bean(p, x - 4, 1080, 0.9)
        else: orchid(p, x, 1160, 0.55)
    hand(p, hx, 1360, 0.9)
    if t > 0.8: p.text((540, 1570), "one by one", BOD, 52, GOLDT + (int(255 * ss((t - 0.8) / 0.3)),))

def s_spice(p, t, D):
    p.k = 1.0
    u = eob(min(1, t / 0.4))
    p.line([(470, 760), (540, 880), (610, 760)], 16, RED)
    p.circle((540, 1000), 150 * u + 1, 8, GOLDT, fill=GOLD)
    if u > 0.6: p.text((540, 1000), "#2", F("ExtraBold"), 120, WHITE)
    for i in range(3): bean(p, 420 + i * 120, 1220, 0.9, int(255 * ss((t - 0.5 - i * 0.12) / 0.3)))

def s_end(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    vine(p, 540, 760, 1560, t * 0.3)
    orchid(p, 600, 1100, 1.3)
    if t > t2:
        q = ((t - t2) % 1.4) / 1.4; heart(p, 600, 880 - 60 * q, 28, RED + (int(255 * (1 - q)),), 4)

PL = [
    ("hook", 5, [(0, "This flower opens for just *one day.*"), (2.5, "If nobody touches it, there’s *no vanilla.*")]),
    ("orchid", 4, [(0, "Vanilla comes from an *orchid.*")]),
    ("bees", 4, [(0, "In Mexico, where it grew wild, local *bees* did the job.")]),
    ("travel", 6, [(0, "But when it was planted in other countries…"), (2.5, "…it flowered and made almost *no pods.*")]),
    ("years", 4, [(0, "For years, nobody could figure out *why.*")]),
    ("boy", 6, [(0, "Then in 1841, an enslaved 12 year old named *Edmond*…"), (2.5, "…found the trick with a *stick and his thumb.*")]),
    ("hand", 5, [(0, "Farmers still pollinate vanilla *by hand*, one flower at a time.")]),
    ("spice", 4, [(0, "That’s why vanilla is the *second most expensive* spice on earth.")]),
    ("send", 4, [(0, "Send this to the friend who always smells like *dessert.*")]),
    ("end", 5, [(0, "The sweetest note in perfume…"), (2.5, "…began with a boy’s *thumb.*")]),
    ("promo", 5, [(0, "Love that warm, sweet *vanilla?*"), (2.5, "Find yours with the *quiz.*")]),
    ("aend", 5, []),
]
SC = dict(hook=s_hook, orchid=s_orchid, bees=s_bees, travel=s_travel, years=s_years, boy=s_boy, hand=s_hand, spice=s_spice, end=s_end,
          send=lambda p, t, D: PC.send_scene(p, t, D, "the vanilla friend"))
ENDLINE = "Next: the flower that only smells at night"
finish(PL, SC, ENDLINE, "build_ep9.py", "e9")
if __name__ == "__main__":
    main(PL, "e9", "perfume_facts_ep9_silent.mp4")
