# Perfume Facts Ep 4: why perfume lasts longer on your clothes
import sys
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
from pf2 import *

def hanger(p, x, y):
    p.line([(x, y - 60), (x, y - 20)], 5); p.line(p.bez((x, y - 60), (x + 26, y - 90), (x + 30, y - 50)), 5)
    p.line([(x - 150, y + 40), (x, y - 20), (x + 150, y + 40), (x - 150, y + 40)], 6)

def s_hook(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 2.5 * BEAT
    if t < t2:
        J = fig(p, 380, 1460, 1.0, look=1, acc=("bun",), eyes="bliss", mouth="smile", arms=((-0.3, -0.2), (2.0, -2.9)))
        h = J["hands"][1]; bottle(p, h[0] + 8, h[1] + 34, 64, label=False, cap_col=GOLD)
        scarf(p, 420, J["neck"][1] + 30, t, 0.6)
        calendar(p, 800, 980, "MON")
    else:
        tt = t - t2
        hanger(p, 560, 1020); scarf(p, 560, 1080, t, 1.0)
        calendar(p, 820, 860, "THU" if tt > 0.25 else "MON", 0.8)
        for i in range(3): wisp(p, 500 + i * 60, 1060, 460 + i * 70, 820, t, amp=20, w0=8, grow=ss((tt - 0.3) / 0.6), phase=i)

def s_warm(p, t, D):
    cam(p, 1.1); ground(p)
    t2 = 2.5 * BEAT
    g = 0.7 + 0.3 * math.sin(t * 4)
    for r, a in ((260, 40), (190, 60), (130, 80)): p.circle((540, 1290), r * g, 0, fill=(240, 150, 110, a))
    fig(p, 540, 1460, 1.0, look=0, acc=("bun",), eyes="dot", mouth="smile")
    p.text((540, 1560), "37°C", F("ExtraBold"), 48, RED)
    for i in range(4):
        q = (t * 0.8 + i / 4) % 1
        x = 430 + i * 70; p.line([(x + 14 * math.sin(q * 12 + i), 1300 - 260 * q + k * 14) for k in range(5)], 5, (230, 120, 90, int(220 * (1 - q))))
    sp = 2.4 if t > t2 else 1.0
    for i in range(6):
        a = -1.3 + i * 0.5
        q = ((t * 0.5 * sp) + i / 6) % 1
        p.dot((540 + 420 * q * math.cos(a) * 0.7, 1180 + 420 * q * math.sin(a)), 16 * (1 - q) + 4, GOLD + (int(255 * (1 - q)),))
    if t > t2: p.text((800, 960), "faster", BOD, 60 * eob(min(1, (t - t2) / 0.3)), RED)

def s_sweat(p, t, D):
    cam(p, 1.2); ground(p)
    t2 = 2.5 * BEAT
    if t < t2:
        J = fig(p, 450, 1460, 1.0, look=1, acc=("bun",), eyes="dot", mouth="o")
        for i in range(4):
            q = (t * 1.2 + i / 4) % 1
            p.circle((440 + i * 30 - 40, 1180 + 120 * q), 9, 3, INK, fill=(150, 190, 230))
    else:
        hanger(p, 540, 1060); scarf(p, 540, 1120, t, 1.0)
        p.text((540, 1320), "no sweat.", BOD, 64 * eob(min(1, (t - t2) / 0.3)), GOLDT)

def s_fabric(p, t, D):
    p.k = 1.0
    t2 = 3 * BEAT
    weave(p, 540, 1180, t, trap=0.0 if t < t2 else 1.0)
    if t >= t2:
        q = ((t - t2) * 0.4) % 1
        p.dot((540 + 40 * math.sin(t), 880 - 200 * q), 12 * (1 - q) + 3, GOLD + (int(255 * (1 - q)),))
        p.text((540, 1560), "slowly…", BOD, 56, GOLDT + (int(255 * ss((t - t2) / 0.3)),))
    else:
        p.text((540, 1560), "cotton · wool", F("Bold"), 40, INK + (int(255 * ss(t / 0.4)),))

def s_catch(p, t, D):
    cam(p, 1.05); ground(p)
    t2 = 2.5 * BEAT
    hanger(p, 300, 1060); scarf(p, 300, 1120, t, 0.8)
    for i in range(2): wisp(p, 280 + i * 40, 1100, 270 + i * 50, 960, t, amp=10, w0=6, grow=1, phase=i)
    J = fig(p, 760, 1460, 1.0, look=-1, acc=("bun",), eyes="bliss", mouth="smile")
    g = ss((t - t2) / 0.6) if t > t2 else 0.25
    for i in range(6):
        a = i * 1.047 + t * 0.5
        wisp(p, 760, 1230, 760 + 340 * math.cos(a) * g + 10, 1200 + 260 * math.sin(a) * g, t, amp=26, w0=9, grow=max(0.2, g), phase=i)
    p.text((300, 1520), "stays the same", BOD, 40, LINE2); p.text((760, 1520), "opens up", BOD, 40, GOLDT + (int(255 * max(0.3, g)),))

def s_silk(p, t, D):
    cam(p, 1.15)
    p.poly([(300, 980), (780, 940), (820, 1420), (260, 1440)], fill=(236, 200, 214), col=INK, w=6)
    for i in range(5): p.line([(320 + i * 90, 1000), (300 + i * 100, 1420)], 3, WHITE + (160,))
    u = ss(t / 0.8)
    if u > 0:
        pts = [(560 + 90 * u * math.cos(a) * (1 + 0.2 * math.sin(a * 5)), 1200 + 70 * u * math.sin(a)) for a in np.linspace(0, 6.283, 24)]
        p.poly(pts, fill=(200, 170, 110, 170), w=0)
    if t > 1.0: p.text((540, 1560), "SILK", F("ExtraBold"), 56, RED)

def s_trick(p, t, D):
    cam(p, 1.1); ground(p)
    t2 = 3 * BEAT
    J = fig(p, 540, 1460, 1.0, look=1, acc=("bun",), eyes="bliss", mouth="smile", arms=((-0.3, -0.2), (2.0, -2.9)))
    h = J["hands"][1]; bottle(p, h[0] + 8, h[1] + 34, 64, label=False, cap_col=GOLD)
    scarf(p, 560, J["neck"][1] + 30, t, 0.6)
    if t > t2:
        for i in range(4): sparkle(p, 380 + i * 110, 1000 - 30 * (i % 2), 18 * ss((t - t2 - i * 0.1) / 0.3), GOLD)
    p.text((300, 1060), "skin", BOD, 46, GOLDT + (int(255 * ss((t - 0.5) / 0.3)),))
    p.text((800, 1120), "scarf", BOD, 46, GOLDT + (int(255 * ss((t - t2) / 0.3)),))

def s_hug(p, t, D):
    cam(p, 1.2); ground(p)
    hanger(p, 760, 1040)
    p.poly([(640, 1080), (880, 1080), (900, 1380), (620, 1380)], fill=(120, 110, 140), col=INK, w=6)
    J = fig(p, 520, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, eyes="bliss", mouth="smile", arms=((1.6, -1.2), (1.5, -1.0)))
    for i in range(3): wisp(p, 760, 1140, 560 + i * 20, 1180, t, amp=12, w0=6, grow=1, phase=i)
    q = (t % 1.4) / 1.4; heart(p, 600, 1020 - 70 * q, 24, RED + (int(255 * (1 - q)),), 4)

PL = [
    ("hook", 5, [(0, "You sprayed your neck on *Monday.*"), (2.5, "On Thursday, your *scarf* still smells of it.")]),
    ("warm", 5, [(0, "Your skin is *warm.*"), (2.5, "That heat sends perfume into the air, so it fades *faster.*")]),
    ("sweat", 5, [(0, "Sweat and skin oils change it too."), (2.5, "Fabric doesn’t *sweat.*")]),
    ("fabric", 6, [(0, "Fibres like *cotton and wool* hold the scent…"), (3, "…and let it go *slowly.* Sometimes for days.")]),
    ("catch", 5, [(0, "But here’s the catch."), (2.5, "On fabric it barely changes. On skin it *opens up.*")]),
    ("silk", 4, [(0, "And on *silk*, perfume can leave a *stain.*")]),
    ("trick", 6, [(0, "The trick? Wear it *both* ways."), (3, "Skin for the trail. Your scarf for *later.*")]),
    ("send", 4, [(0, "Send this to the friend whose hoodie always smells *amazing.*")]),
    ("hug", 4, [(0, "It’s why their jacket still smells like *them.*")]),
    ("promo", 5, [(0, "Find a scent worth leaving *behind.*"), (2.5, "Take the *quiz.*")]),
    ("aend", 5, []),
]
SC = dict(hook=s_hook, warm=s_warm, sweat=s_sweat, fabric=s_fabric, catch=s_catch, silk=s_silk, trick=s_trick, hug=s_hug,
          send=lambda p, t, D: PC.send_scene(p, t, D, "the hoodie friend"))
ENDLINE = "Next: the Indian town that bottles rain"
finish(PL, SC, ENDLINE, "build_ep4.py", "e4")
if __name__ == "__main__":
    main(PL, "e4", "perfume_facts_ep4_silent.mp4")
