# Perfume Facts Ep 5: India bottled the smell of rain (mitti attar + petrichor)
import sys
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
from pf2 import *

def s_hook(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    cloud(p, 540, 880, 1.0)
    rain(p, 420, 660, 960, 1300, t, n=18)
    label_bottle(p, 540, 1480, 300 * eob(min(1, max(0.01, (t - 0.3) / 0.4))), "RAIN")
    if t > t2:
        for i in range(5): sparkle(p, 360 + i * 90, 1120 - 30 * (i % 2), 18 * ss((t - t2 - i * 0.08) / 0.3), GOLD)

def s_smell(p, t, D):
    cam(p, 1.05)
    t2 = 2.5 * BEAT
    wet = ss((t - 0.4) / 1.2)
    cracked(p, 1400, wet=wet)
    cloud(p, 540, 860, 1.1)
    rain(p, 360, 720, 940, 1390, t, n=24, a=min(1, t / 0.4))
    for i in range(4): wisp(p, 380 + i * 110, 1395, 360 + i * 120, 1120, t, amp=18, w0=8, col=EARTH, grow=wet, phase=i)
    if t > t2: p.text((540, 1600), "PETRICHOR", F("ExtraBold"), 88 * eob(min(1, (t - t2) / 0.3)), INK)

def s_geo(p, t, D):
    p.k = 1.0
    t2 = 3 * BEAT
    if t < t2:
        p.circle((540, 1180), 300, 10, INK, fill=(246, 240, 226))
        bacteria(p, 540, 1180, t, n=8, s=1.2)
        p.rrect(760, 1420, 1000, 1480, 12, 5, INK, WHITE); p.text((880, 1450), "x 1000", F("Bold"), 34, INK)
        if t > 1.2: p.text((540, 1600), "GEOSMIN", F("ExtraBold"), 80, GOLDT + (int(255 * ss((t - 1.2) / 0.3)),))
    else:
        pool(p, t, 1.0)
        u = eob(min(1, (t - t2) / 0.3))
        p.text((540, 1580), "5 parts per TRILLION", F("ExtraBold"), 56 * u, RED)
        p.line([(560, 1330), (700, 1120)], 4, GOLDT); p.text((760, 1090), "this much", BOD, 44, GOLDT)

def s_why(p, t, D):
    cam(p, 1.15); ground(p)
    rain(p, 200, 900, 880, 1450, t, n=30)
    fig(p, 520, 1460, 1.0, look=0.2, acc=("bun",), eyes="bliss", mouth="smile", arms=((-2.6, 3.0), (2.6, -3.0)))
    for i, x in enumerate((240, 780, 860)):
        u = ss((t - 0.4 - i * 0.2) / 0.6)
        if u > 0:
            p.line([(x, 1460), (x, 1460 - 120 * u)], 6, (90, 140, 80))
            p.poly([(x, 1460 - 100 * u), (x - 40 * u, 1430 - 120 * u), (x, 1420 - 100 * u)], fill=(120, 170, 90), col=INK, w=3)

def s_clay(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 1.5 * BEAT
    p.poly([(80, 1460), (300, 1360), (520, 1460)], fill=(190, 160, 120), col=INK, w=5)
    waves(p, 1440, t, 540, 1000)
    p.text((780, 1520), "Ganga", BOD, 46, LINE2)
    if t > t2:
        u = ss((t - t2) / 0.5)
        p.rrect(360, 1000, 720, 1240, 30, 7, INK, (160, 100, 70))
        p.rrect(470, 1110, 610, 1240, 60, 6, INK, (60, 40, 30))
        fire(p, 540, 1240, t, 0.9)
        rng = random.Random(4)
        for i in range(6):
            x = lerp(300, 420 + i * 40, u); y = lerp(1400, 1180 - (i % 2) * 20, u)
            p.poly([(x - 22, y), (x + 18, y - 12), (x + 24, y + 14), (x - 10, y + 20)], fill=CLAY, col=INK, w=3)

def s_distil(p, t, D):
    p.k = 1.0
    t2 = 3 * BEAT
    deg(p, 300, 1180, t, 0.9)
    p.line(p.bez((340, 1060), (520, 900), (700, 980), (760, 1120)), 12, (180, 150, 90))
    p.line(p.bez((340, 1060), (520, 900), (700, 980), (760, 1120)), 3, INK)
    receiver(p, 780, 1230, t, 0.85)
    q = (t * 0.7) % 1
    pt = p.bez((340, 1060), (520, 900), (700, 980), (760, 1120))[int(q * 20)] if True else None
    p.dot(pt, 12, (190, 200, 220))
    p.text((780, 1400), "sandalwood oil", BOD, 40, GOLDT)
    if t > t2: p.text((540, 1600), "DEG BHAPKA", F("ExtraBold"), 72 * eob(min(1, (t - t2) / 0.3)), COPPER)

def s_days(p, t, D):
    p.k = 1.0
    n = min(60, 1 + int((t / max(0.5, D - 0.6)) * 60))
    calendar(p, 540, 1180, f"DAY {n}", 1.6)
    if n >= 60:
        for i in range(5): sparkle(p, 340 + i * 100, 950 - 30 * (i % 2), 18, GOLD)

def s_name(p, t, D):
    p.k = 1.0
    label_bottle(p, 540, 1460, 340 * eob(min(1, max(0.01, t / 0.4))), "MITTI")
    for i in range(3): wisp(p, 500 + i * 40, 1080, 460 + i * 60, 860, t, amp=16, w0=7, col=EARTH, grow=ss((t - 0.4) / 0.6), phase=i)

def s_home(p, t, D):
    cam(p, 1.1)
    p.rrect(240, 900, 840, 1460, 8, 7, INK, (200, 214, 222))
    rain(p, 250, 830, 910, 1450, t, n=26)
    p.line([(240, 1180), (840, 1180)], 6); p.line([(540, 900), (540, 1460)], 6)
    p.rrect(200, 1440, 880, 1480, 6, 6, INK, (214, 190, 150))
    fig(p, 540, 1640, 1.0, look=0, acc=("pony",), dress=WHITE, eyes="bliss", mouth="smile")
    if t > 2.0:
        q = ((t - 2.0) % 1.4) / 1.4; heart(p, 540, 1340 - 60 * q, 26, RED + (int(255 * (1 - q)),), 4)

PL = [
    ("hook", 5, [(0, "There’s a town in India that sells the smell of *rain.*"), (2.5, "In a tiny *bottle.*")]),
    ("smell", 5, [(0, "You know that smell when the first rain hits dry ground?"), (2.5, "It has a name: *petrichor.*")]),
    ("geo", 6, [(0, "It comes from tiny soil bacteria that make *geosmin.*"), (3, "Some noses can catch it at just *5 parts per trillion.*")]),
    ("why", 4, [(0, "Some scientists think we love it because rain once meant *survival.*")]),
    ("clay", 5, [(0, "Now here’s the crazy part."), (1.5, "In *Kannauj*, perfumers bake clay from the banks of the *Ganga*…")]),
    ("distil", 6, [(0, "…and distil it into *sandalwood oil*, in copper pots over a fire."), (3, "The old way. *Deg bhapka.*")]),
    ("days", 3, [(0, "Some batches take up to *60 days.*")]),
    ("name", 4, [(0, "They call it *mitti attar.* The smell of earth.")]),
    ("send", 4, [(0, "Send this to the friend who lives for the *first rain.*")]),
    ("home", 5, [(0, "Because some smells aren’t just smells."), (2.5, "They’re *home.*")]),
    ("promo", 5, [(0, "Find the scent that feels like *yours.*"), (2.5, "Take the *quiz.*")]),
    ("aend", 5, []),
]
SC = dict(hook=s_hook, smell=s_smell, geo=s_geo, why=s_why, clay=s_clay, distil=s_distil, days=s_days, name=s_name, home=s_home,
          send=lambda p, t, D: PC.send_scene(p, t, D, "the first-rain friend"))
ENDLINE = "Next: why one smell can bring someone back"
finish(PL, SC, ENDLINE, "build_ep5.py", "e5")
if __name__ == "__main__":
    main(PL, "e5", "perfume_facts_ep5_silent.mp4")
