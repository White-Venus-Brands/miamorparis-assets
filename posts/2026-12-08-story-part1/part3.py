# The Banned Perfume, Part 3: the finale
import sys, math, random
import story_lib as L
from story_lib import *
from story_extra import *

def s_recap(p, t, D):
    gate_scene(p, t, D, man=True, riya="window", push=0.04)

def s_hatoff(p, t, D):
    u = ss((t - 0.3) / 0.5)
    pose = dict(arms=((-0.3, -0.2), (lerp(0.3, 2.7, u) if u < 1 else lerp(2.7, 0.9, ss((t - 0.9) / 0.4)), lerp(0.2, -2.9, u) if u < 1 else lerp(-2.9, 0.7, ss((t - 0.9) / 0.4)))))
    hat = "on" if u < 0.5 else "hand"
    _, R_, T_ = gate_scene(p, t, D, man=True, riya="gate", hat=hat, theo_pose=dict(pose, mouth="smile" if t > 1.4 else None),
                           riya_pose=dict(arms=((-0.35, 1.45), (0.35, -1.45))))

def s_number(p, t, D):
    gate_scene(p, t, D, man=True, riya="gate", hat="hand", theo_pose=dict(arms=((-0.3, -0.2), (0.9, 0.7))),
               riya_pose=dict(arms=((-0.8, 0.7), (0.8, -0.7)), eyes="dot"))

def s_group(p, t, D):
    msgs = [(-9, "Who parked in MY spot??", "l", "Sharma uncle"), (-9, "Water off tomorrow, 2 to 4 pm.", "l", "Mrs Kapoor"),
            (0.6, "Hi! I’m new in B-12. Who lives in B-11?", "l", "Théo")]
    phone_chat(p, t, D, "B-Block Residents", "142 members", msgs, avatar="B")

def s_balcony(p, t, D):
    balconies(p, t, D)
    fig(p, 300, 1300, 0.9, look=1, acc=("pony",), dress=WHITE, eyes="bliss")
    T = fig(p, 790, 1300, 0.9, look=-1, eyes="bliss" if t < 1.6 else "wide", lean=-0.08)
    wisp(p, 330, 1080, 760, 1050, t, amp=30, w0=8, grow=ss(t / 1.2))
    railing(p)

def s_sorry(p, t, D):
    gate_scene(p, t, D, man=True, riya="gate", hat="hand", theo_pose=dict(arms=((-2.4, 2.6), (0.9, 0.7))),
               riya_pose=dict(arms=((-0.8, 0.7), (0.8, -0.7))))

def s_stranger(p, t, D):
    gate_scene(p, t, D, man=True, riya="gate", hat="hand", theo_pose=dict(arms=((-0.3, -0.2), (0.9, 0.7)), mouth="smile"),
               riya_pose=dict(arms=((-0.3, -0.2), (0.3, 0.2)), mouth="smile" if t > 1.0 else None))

def s_envelope(p, t, D):
    u = ss((t - 0.3) / 0.9)
    _, R_, T_ = gate_scene(p, t, D, man=True, riya="gate", hat="hand", theo_pose=dict(arms=((-1.1, -1.5), (0.9, 0.7))),
                           riya_pose=dict(arms=((-0.3, -0.2), (lerp(0.3, 1.2, u), lerp(0.2, 1.5, u)))))
    a = T_["hands"][0]; b = R_["hands"][1]; x, y = lerp(a[0], b[0] + 20, u), lerp(a[1], b[1], u) - 30
    p.rrect(x - 50, y - 32, x + 50, y + 32, 4, 4, INK, WHITE); p.line([(x - 50, y - 32), (x, y + 4), (x + 50, y - 32)], 3)
    p.dot((x, y + 4), 11, GOLD)

LET = [("Élise,", INK, 64), ("I wore it so the whole room", INK, 50), ("would know who I loved.", INK, 50)]
def s_letter(p, t, D):
    letter(p, LET, t, 0.3, D=D)

def s_letter2(p, t, D):
    def ex(p, t):
        u = ss(t / 0.25); p.text((250, 1200), "Not her.", BOD, 70, INK + (int(255 * u),), anchor="lm")
        u2 = ss((t - 0.7) / 0.25); p.text((560, 1200), "You.", BOD, 96, GOLDT + (int(255 * u2),), anchor="lm")
        u3 = ss((t - 1.3) / 0.3); p.text((640, 1370), "— Henri", BOD, 50, INK + (int(255 * u3),), anchor="lm")
        if t > 0.8: heart(p, 790, 1185, 26 * eob((t - 0.8) / 0.3), GOLD, 5)
    letter(p, LET, t + 10, 0.0, extra=lambda p_, tt: ex(p_, t), D=D, push=0.0)

def s_apart(p, t, D):
    mapscene(p, t, D, 1.0, ship_on=False, figs=True, fade_line=ss((t - 0.4) / 1.4))

def s_home(p, t, D):
    balconies(p, t, D)
    fig(p, 300, 1300, 0.9, look=1, acc=("pony",), dress=WHITE)
    fig(p, 790, 1300, 0.9, look=-1, mouth="smile")
    for i in range(3): wisp(p, 330, 1080 + i * 20, 760, 1060 - i * 15, t + i, amp=22 + i * 8, w0=7 - i, grow=ss((t - i * 0.2) / 1.0), phase=i)
    railing(p)

def s_spray(p, t, D): L.sc_spray(p, t, D)

def s_together(p, t, D):
    balconies(p, t, D, push=0.08)
    fig(p, 330, 1300, 0.9, look=1, acc=("pony",), dress=WHITE, mouth="smile", eyes="bliss")
    T = fig(p, 760, 1300, 0.9, look=-1, mouth="smile", arms=((-0.3, -0.2), (0.9, 0.7)))
    h = T["hands"][1]; hat_at(p, h[0] + 4, h[1] + 4, 27)
    wisp(p, 360, 1070, 730, 1060, t, amp=16, w0=6)
    heart(p, 545, 990 - 8 * math.sin(t * 3), 30 * eob(t / 0.4), GOLD, 6)
    railing(p)

def c_theend(img, t):
    d = ImageDraw.Draw(img, "RGBA"); u = ss(t / 0.4)
    d.text((W / 2, 900), "The End.", font=BOD(140, 600), fill=GOLDT + (int(255 * u),), anchor="mm")
    u2 = ss((t - 0.5) / 0.4); d.text((W / 2, 1060), "A MI AMOR PARIS STORY", font=MON(32, "Medium"), fill=LINE2 + (int(255 * u2),), anchor="mm")
    d.line([(W / 2 - 60 * u2, 1120), (W / 2 + 60 * u2, 1120)], fill=GOLD + (int(255 * u2),), width=3)

L.CARDS["theend"] = c_theend
L.SCENES.update(recap3=s_recap, hatoff=s_hatoff, number=s_number, group=s_group, balcony=s_balcony, sorry=s_sorry, stranger=s_stranger,
                envelope=s_envelope, letter=s_letter, letter2=s_letter2, apart=s_apart, home=s_home, spray3=s_spray, together=s_together)
PL3 = [
    ("recap3", 5, [(0, "Previously: Élise’s lost bottle, a family secret… and a man at Riya’s *gate.*")]),
    ("hatoff", 6, [(0, "He took off his hat."), (2.5, "“I’m Théo. *Henri was my great-grandfather.*”")]),
    ("number", 3, [(0, "“How did you get my number?”")]),
    ("group", 4, [(0, "“Your society *WhatsApp group.*”")]),
    ("balcony", 5, [(0, "“I moved in next door. Last night, I smelled it from my balcony.”")]),
    ("sorry", 5, [(0, "“Sorry about the text. Whoever smells it *never forgets* the wearer.”")]),
    ("stranger", 4, [(0, "“I didn’t want you to waste it on a *stranger.*”")]),
    ("envelope", 4, [(0, "Then he gave her a letter Henri never sent.")]),
    ("letter", 7, []),
    ("letter2", 3, []),
    ("apart", 3, [(0, "Henri never found her.")]),
    ("home", 5, [(0, "But 100 years later, the scent found its way *home.*")]),
    ("spray3", 3, [(0, "So Riya sprayed it once more.")]),
    ("together", 4, [(0, "This time, she *didn’t take it off.*")]),
    ("theend", 3, []),
    ("promo", 4, [(0, "Find the scent they’ll *remember.*")]),
    ("end", 5, []),
]
L.setup(PL3)
L.PROMO = [("derossa.png", 470, 290, 0.0), ("flora5_perf.png", 500, 540, 0.15), ("liita.png", 470, 790, 0.3)]
L.PROMO_WISPS = False

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        L.stills([float(x) for x in sys.argv[2:]], "p3")
    else:
        L.run(L.OUT + "story_p3_silent.mp4")
