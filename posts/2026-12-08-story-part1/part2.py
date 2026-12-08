# The Banned Perfume, Part 2: "Who sent the text?"
import sys, math, random
import story_lib as L
from story_lib import *
from story_extra import *

def s_recap(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p); top = bottle(p, 330, 1460, 300)
    wisp(p, top[0], top[1], top[0] - 40, top[1] - 260, t, amp=24)
    stamp_at(p.im, 330, 1290, 0.46, 0.9)
    J = fig(p, 790, 1460, 1.0, look=-1, acc=("veil", "flower"), dress=WHITE, eyes="wide", lean=-0.2, arms=((-0.4, -0.3), (0.3, 0.2)))
    if t > 3 * BEAT - 0.1:
        u = eob((t - 3 * BEAT + 0.1) / 0.3); x, y = 560, 960
        p.rrect(x - 70 * u, y - 120 * u, x + 70 * u, y + 120 * u, 18, 6, INK, (250, 247, 240))
        p.rrect(x - 55 * u, y - 50 * u, x + 50 * u, y - 10 * u, 18, 0, None, (226, 220, 208))

def s_defiant(p, t, D):
    p.cx, p.cy = 540, 1200; p.k = 1.1 + 0.05 * t / D
    ground(p)
    for i in range(4):
        a = i * 1.57 + 0.4; wisp(p, 560, 1150, 560 + 440 * math.cos(a), 1150 + 360 * math.sin(a), t + 2, amp=30, w0=5, alpha=0.5, phase=i)
    tp = 2.5 * BEAT
    if t < tp:
        fig(p, 540, 1460, 1.0, look=0, acc=("pony",), dress=WHITE, arms=((-0.35, 1.45), (0.35, -1.45)), mouth=None)
    else:
        J = fig(p, 540, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, arms=((0.3, 0.2), (0.6, -1.7)))
        h = J["hands"][1]; px, py = h[0] + 8, h[1] - 30
        p.rrect(px - 24, py - 42, px + 24, py + 42, 8, 5, INK, (40, 36, 32)); p.rrect(px - 17, py - 33, px + 17, py + 30, 3, 0, None, (255, 236, 190))
        for i in range(3):
            if (t - tp) * 6 > i: p.dot((px - 10 + i * 10, py), 3, INK)

THREAD = [(-9, "Take it off. Now.", "l"), (-9, "Who is this?", "r")]
def s_chat1(p, t, D):
    phone_chat(p, t, D, "Unknown", "online", THREAD + [(0.9, "Someone who knows what really happened at that wedding.", "l")])

def s_flash(p, t, D):
    L.sc_wedding(p, 3 * BEAT + 0.6 + t, D)

def s_memory(p, t, D):
    p.cx, p.cy = 540, 1150; p.k = 1.0 + 0.05 * t / D
    ground(p)
    J = fig(p, 420, 1460, 1.35, look=1, acc=("veil", "flower"), dress=WHITE, eyes="wide")
    hc = J["hc"]; u = eob((t - 0.3) / 0.35)
    if u > 0:
        p.dot((hc[0] + 70, hc[1] - 40), 9 * u); p.dot((hc[0] + 105, hc[1] - 80), 13 * u)
        c = (hc[0] + 250, hc[1] - 190); p.circle(c, 140 * u, 5, INK, fill=WHITE)
        if u > 0.7:
            fig(p, c[0], c[1] + 100, 0.6, look=-0.4, acc=("bun",), dress=WHITE)
            wisp(p, c[0] - 60, c[1] + 70, c[0] + 80, c[1] - 80, t, amp=14, w0=5)
    wisp(p, 900, 1000, hc[0] + 30, hc[1] + 10, t, amp=20, w0=7, alpha=0.8)

def s_sisters(p, t, D):
    p.k = 1.0 + 0.05 * t / D
    x0, x1, y0, y1 = 250, 830, 800, 1380
    p.rrect(x0, y0, x1, y1, 8, 10, INK, (214, 190, 150)); p.rrect(x0 + 40, y0 + 40, x1 - 40, y1 - 100, 4, 4, INK, WHITE)
    fig(p, 450, 1240, 0.95, look=0.3, acc=("bun",), dress=WHITE, arms=((-0.3, -0.2), (0.6, 0.9)))
    fig(p, 630, 1240, 0.95, look=-0.3, acc=("bob", "flower"), dress=WHITE, arms=((-0.6, -0.9), (0.3, 0.2)))
    p.text((540, y1 - 50), "Élise & Margot, 1919", BOD, 40, INK)
    u = ss((t - 0.4) / 0.6); p.line(p.bez((450, 980), (540, 920 - 30 * u), (630, 980)), 5, GOLD + (int(255 * u),))

def s_walkout(p, t, D):
    p.k = 1.0 + 0.03 * t / D
    ground(p)
    cx, base, r = 400, 1460, 300
    arch = [(cx + r * math.cos(a), base - 240 - r * 0.9 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    p.line([(cx + r, base), (cx + r, base - 240)], 6, LINE2); p.line([(cx - r, base), (cx - r, base - 240)], 6, LINE2); p.line(arch, 6, LINE2)
    fig(p, 330, 1460, 1.0, look=1, acc=("hat",), eyes="wide")
    tv = 2.0 * BEAT
    if t < tv:
        fig(p, 470, 1460, 1.0, look=-1, acc=("veil", "flower"), dress=WHITE, arms=((-0.3, -0.2), (lerp(0.3, 2.6, ss(t / 0.6)), lerp(0.2, -2.9, ss(t / 0.6)))))
    else:
        v = p.bez((440, 1456), (480, 1420), (540, 1440), (600, 1456)); p.poly(v + [(440, 1456)], fill=(255, 255, 255, 170), col=INK + (140,), w=3)
        u = (t - tv) / (D - tv); ph = t * 9
        fig(p, lerp(500, 1150, u), 1460, 1.0, look=1, acc=("flower",), dress=WHITE, legs=(0.3 * math.sin(ph), -0.3 * math.sin(ph)),
            arms=((-0.3 * math.sin(ph), -0.3 * math.sin(ph)), (0.3 * math.sin(ph), 0.3 * math.sin(ph))))

def s_chief(p, t, D):
    p.k = 1.0 + 0.05 * t / D
    ground(p)
    u = ss((t - 0.4) / 0.4)
    C = fig(p, 720, 1460, 1.2, look=-1, acc=("cap",), arms=((lerp(-0.3, -1.5, u), lerp(-0.2, -1.6, u)), (0.3, 0.2)))
    stache(p, C, -1, 1.2)
    fig(p, 330, 1460, 0.95, look=1, lean=-0.15 * u, acc=("bun",), dress=WHITE, eyes="wide", arms=((-0.4, lerp(-0.3, -2.6, u)), (0.5, lerp(0.3, 2.8, u))))
    p.rrect(150, 1000, 480, 1100, 8, 5, INK, WHITE); p.text((315, 1050), "Élise · Parfums", BOD, 36, INK)
    if t > 1.2: L.stamp_on  # noqa
    if t > 1.3: stamp_at(p.im, 315, 1050, 0.3, 0.9 * ss((t - 1.3) / 0.12))

def s_ship(p, t, D):
    p.k = 1.0
    eiffel(p, 140, 1290, 260)
    p.line([(60, 1290), (260, 1290)], 4, LINE2)
    u = ss(t / D); s_ = lerp(1.0, 0.45, u)
    ship(p, lerp(420, 860, u), lerp(1290, 1230, u), s_, t)
    waves(p, 1300, t)

def s_nani(p, t, D):
    p.k = 1.0 + 0.04 * t / D
    ground(p)
    p.rrect(140, 820, 440, 1100, 6, 5, INK, (255, 244, 220)); p.line([(290, 820), (290, 1100)], 4); p.line([(140, 960), (440, 960)], 4)
    kite_t = t; L.kite(p, 220, 900, kite_t, 0.45)
    N = fig(p, 700, 1460, 0.95, look=-1, lean=-0.12, acc=("bun",), dress=(240, 232, 214), arms=((-0.4, -0.3), (0.4, 0.15)))
    glasses(p, N, -1, 0.95); h = N["hands"][1]; p.line([h, (h[0] + 30, 1460)], 6, LINE2)
    R_ = fig(p, 470, 1460, 1.0, look=1, acc=("pony",), dress=WHITE, arms=((-0.3, -0.2), (1.1, 1.4)))
    h = R_["hands"][1]; bottle(p, h[0] + 6, h[1] + 30, 80)

def s_map(p, t, D):
    mapscene(p, t, D, ss(t / (D * 0.85)), pulse_t=6 * BEAT)

def s_tree(p, t, D): tree(p, t, D)

def s_chat2(p, t, D):
    msgs = THREAD + [(-9, "Someone who knows what really happened at that wedding.", "l"), (0.9, "I’m outside.", "l")]
    phone_chat(p, t, D, "Unknown", "online", msgs, push=0.09)

def s_gate(p, t, D):
    gate_scene(p, t, D, man=True, riya="window", push=0.08)

L.SCENES.update(recap=s_recap, defiant=s_defiant, chat1=s_chat1, flash=s_flash, memory=s_memory, sisters=s_sisters, walkout=s_walkout,
                chief=s_chief, ship=s_ship, nani=s_nani, map=s_map, tree=s_tree, chat2=s_chat2, gate=s_gate)
PL2 = [
    ("recap", 5, [(0, "Previously: a banned perfume, a frozen bride, and a text:"), (3, "*“Take it off. Now.”*")]),
    ("defiant", 5, [(0, "Riya didn’t take it off."), (2.5, "She replied: *“Who is this?”*")]),
    ("chat1", 5, []),
    ("flash", 5, [(0, "Paris, 1926. The bride didn’t freeze because of Henri.")]),
    ("memory", 4, [(0, "She froze because she *knew* that scent.")]),
    ("sisters", 4, [(0, "The bride was Élise’s *sister.*")]),
    ("walkout", 5, [(0, "She took off her veil… and *walked out.*")]),
    ("chief", 5, [(0, "Henri’s father, the police chief, blamed Élise.")]),
    ("ship", 4, [(0, "He shut her shop and sent her *far away.*")]),
    ("nani", 4, [(0, "Delhi. Riya asks her nani about the bottle.")]),
    ("map", 6, [(0, "“It was my nani’s. She sailed from Paris…"), (4, "…to *Pondicherry.*”")]),
    ("tree", 5, [(0, "Élise was Riya’s *great-great-grandmother.*")]),
    ("chat2", 4, []),
    ("gate", 4, [(0, "At the gate stood a man in a *hat.*")]),
    ("part2", 3, []),
    ("promo", 4, [(0, "Every family has a scent story. *Start yours.*")]),
    ("end", 5, []),
]
L.setup(PL2)
L.NEXT = ("Part 3", "tomorrow.", "THE FINALE · FOLLOW SO YOU DON’T MISS IT")
L.PROMO = [("flora5_perf.png", 580, 540, 0.0)]

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        L.stills([float(x) for x in sys.argv[2:]], "p2")
    else:
        L.run(L.OUT + "story_p2_silent.mp4")
