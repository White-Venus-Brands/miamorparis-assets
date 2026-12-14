# Perfume Facts Ep 6: why one smell can bring someone back (smell + memory)
import sys
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
from pf2 import *

def rewind(p, x, y, u):
    if u <= 0: return
    a = int(255 * u)
    for k in range(2):
        dx = x - 40 + k * 46
        p.poly([(dx + 30, y - 30), (dx + 30, y + 30), (dx - 20, y)], fill=GOLD + (a,), w=0)

def s_hook(p, t, D):
    cam(p, 1.2); ground(p)
    t2 = 2.0 * BEAT
    u = 0 if t < t2 else ss((t - t2) / 0.8)
    J = kidify(p, 500, t, u)
    for i in range(3): wisp(p, 760, 1300, 560, J["hc"][1] + 10 + i * 10, t, amp=14, w0=7, grow=1, phase=i)
    if t > t2:
        rewind(p, 500, 980, 1 - abs(2 * u - 1) if u < 1 else 0.0)
        if u > 0.6: p.text((720, 1000), "age 8", BOD, 54, GOLDT + (int(255 * ss((u - 0.6) / 0.3)),))

def pot(p, x, y, t):
    p.rrect(x - 90, y - 50, x + 90, y + 50, 20, 6, INK, (120, 120, 126)); p.line([(x - 120, y - 30), (x - 90, y - 30)], 8); p.line([(x + 90, y - 30), (x + 120, y - 30)], 8)
    for i in range(3): wisp(p, x - 40 + i * 40, y - 60, x - 50 + i * 50, y - 220, t, amp=12, w0=6, col=(170, 160, 150), grow=1, phase=i)

def notebook(p, x, y):
    p.rrect(x - 80, y - 110, x + 80, y + 110, 8, 6, INK, (220, 230, 240))
    for i in range(6): p.line([(x - 60, y - 70 + i * 30), (x + 60, y - 70 + i * 30)], 2, RAIN)
    p.line([(x - 70, y - 110), (x - 70, y + 110)], 4, RED)

def s_things(p, t, D):
    p.k = 1.0
    t2 = 2.5 * BEAT
    if t > 0.1: pot(p, 280, 1240, t)
    if t > 0.9: notebook(p, 560, 1220)
    if t > t2: bottle(p, 820, 1340, 200 * eob(min(1, (t - t2) / 0.3)) + 1, label=False, cap_col=INK)
    p.text((280, 1420), "nani’s kitchen", BOD, 36, LINE2);
    if t > 0.9: p.text((560, 1420), "school", BOD, 36, LINE2)
    if t > t2: p.text((820, 1420), "dad", BOD, 36, LINE2)

def eye(p, x, y):
    p.poly([(x - 70, y), (x, y - 40), (x + 70, y), (x, y + 40)], fill=WHITE, col=INK, w=5); p.dot((x, y), 18)

def s_short(p, t, D):
    p.k = 1.0
    t2 = 1.5 * BEAT
    brain2(p, 760, 1000, 0.8)
    eye(p, 200, 1300); p.circle((480, 1340), 40, 5, INK, fill=(220, 220, 224)); p.text((480, 1410), "relay", F("Bold"), 26, LINE2)
    q = (t * 0.7) % 1
    pts = [(260, 1300), (440, 1340), (520, 1340), (700, 1080)]
    p.line(pts, 4, LINE2 + (160,))
    seg = min(2, int(q * 3)); f = q * 3 - seg
    a, b = pts[seg], pts[seg + 1]; p.dot((lerp(a[0], b[0], f), lerp(a[1], b[1], f)), 10, LINE2)
    big_nose(p, 220, 760, 0.6) if False else p.poly([(200, 640), (240, 760), (290, 840), (250, 860), (190, 850)], fill=(236, 214, 190), col=INK, w=6)
    if t > t2:
        u = ss((t - t2) / 0.4); q2 = ((t - t2) * 1.6) % 1
        p.line([(290, 800), (690, 1010)], 9, GOLD + (int(255 * u),))
        p.dot((lerp(290, 690, q2), lerp(800, 1010, q2)), 14, GOLD)
        p.text((470, 820), "shortcut", BOD, 46, GOLDT + (int(255 * u),))

def s_parts(p, t, D):
    p.k = 1.0
    t2 = 3 * BEAT
    brain2(p, 540, 1150, 1.6, lit=(ss(t / 0.5), ss((t - t2) / 0.5) if t > t2 else 0))
    p.text((300, 1500), "emotion", BOD, 50, (200, 90, 90, int(255 * ss(t / 0.5))))
    if t > t2: p.text((760, 1500), "memory", BOD, 50, GOLDT + (int(255 * ss((t - t2) / 0.5)),))

def s_study(p, t, D):
    p.k = 1.0
    p.rrect(150, 1000, 450, 1300, 10, 6, INK, WHITE); p.rrect(180, 1030, 420, 1220, 4, 0, None, (200, 214, 222))
    p.poly([(190, 1210), (260, 1120), (320, 1180), (360, 1140), (410, 1210)], fill=(150, 170, 140), w=0)
    p.poly([(640, 1060), (690, 1180), (740, 1260), (700, 1280), (630, 1270)], fill=(236, 214, 190), col=INK, w=6)
    u = ss((t - 0.6) / 0.6)
    p.circle((300, 860), 60 + 10 * u, 4, INK + (150,), fill=(230, 230, 230))
    p.circle((700, 820), 60 + 70 * u, 6, INK, fill=GOLD + (int(120 + 100 * u),))
    if u > 0.5:
        for i in range(4): sparkle(p, 640 + i * 40, 800 - 20 * (i % 2), 14, WHITE)
    p.text((300, 1380), "picture", BOD, 44, LINE2); p.text((700, 1380), "smell", BOD, 44, GOLDT)

def s_future(p, t, D):
    cam(p, 1.15); ground(p)
    t2 = 2.0 * BEAT
    J = fig(p, 420, 1460, 1.0, look=1, acc=("bun",), eyes="bliss", mouth="smile", arms=((-0.3, -0.2), (2.0, -2.9)))
    h = J["hands"][1]; bottle(p, h[0] + 8, h[1] + 34, 64, label=False, cap_col=GOLD)
    fig(p, 720, 1460, 1.0, look=-1, acc=("hat",), eyes="bliss" if t > t2 else "dot", mouth="smile")
    for i in range(3): wisp(p, 440, 1230, 690, 1220 - i * 20, t, amp=16, w0=7, grow=ss((t - 0.3) / 0.8), phase=i)
    if t > t2:
        u = ss((t - t2) / 0.5)
        p.circle((760, 960), 90 * u, 5, INK, fill=(250, 240, 214))
        heart(p, 760, 960, 30 * u + 1, RED, 4)

def s_crowd(p, t, D):
    cam(p, 1.0); ground(p)
    t2 = 2.5 * BEAT
    xs = [110, 230, 350, 730, 850, 970]
    for i, x in enumerate(xs): fig(p, x, 1460, 0.85, look=(-1 if i % 2 else 1) * 0.3, acc=(("hat",), (), ("bob",), (), ("pony",), ())[i], eyes="dot")
    look = -1 if t > t2 else 1
    if t > t2:
        g = ss((t - t2) / 0.4)
        p.circle((540, 1300), 150 * g, 0, fill=GOLD + (60,))
    fig(p, 540, 1460, 1.15, look=look, acc=("hat",), eyes="wide" if t > t2 else "dot", mouth="o" if t > t2 else None)
    for i in range(3): wisp(p, 980, 1180, 580, 1200 - i * 14, t, amp=16, w0=7, grow=ss((t - 0.5) / 0.8), phase=i)

PL = [
    ("hook", 5, [(0, "One smell…"), (2, "…and suddenly you’re *eight years old* again.")]),
    ("things", 5, [(0, "Your nani’s kitchen. A school notebook."), (2.5, "Your dad’s *perfume.*")]),
    ("short", 6, [(0, "Here’s why."), (1.5, "Sight and sound take the long way. Smell takes a *shortcut.*")]),
    ("parts", 6, [(0, "It goes almost straight to the *amygdala*, your emotion centre…"), (3, "…right next to the *hippocampus*, where memories are made.")]),
    ("study", 5, [(0, "In one study, smells brought back memories that felt *clearer and more emotional* than pictures did.")]),
    ("future", 5, [(0, "Which means right now…"), (2, "…you’re making someone’s *future memory.*")]),
    ("crowd", 5, [(0, "One day, they’ll smell your perfume in a crowd…"), (2.5, "…and *turn around*, looking for you.")]),
    ("send", 4, [(0, "Send this to the person whose scent you’d know *anywhere.*")]),
    ("promo", 6, [(0, "So choose the scent you want to be *remembered* by."), (3, "Find it with the *quiz.*")]),
    ("aend", 5, []),
]
SC = dict(hook=s_hook, things=s_things, short=s_short, parts=s_parts, study=s_study, future=s_future, crowd=s_crowd,
          send=lambda p, t, D: PC.send_scene(p, t, D, "my person"))
ENDLINE = "Next: the sick tree that makes oud"
finish(PL, SC, ENDLINE, "build_ep6.py", "e6")
if __name__ == "__main__":
    main(PL, "e6", "perfume_facts_ep6_silent.mp4")
