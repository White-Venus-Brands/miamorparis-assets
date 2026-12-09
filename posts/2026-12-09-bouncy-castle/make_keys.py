import sys, os
os.environ["SKETCH"] = "1"
sys.argv = ["x", "0"]
import vo_bounce as V, story_lib as L, build_bounce2 as B
from PIL import Image
import math
L.draw_text = lambda *a, **k: None
V.draw_text_vo = lambda *a, **k: None
def snap(t, name):
    Image.frombytes("RGB", (1080, 1920), V.render(int(round(t * 25)))).save(f"keys/{name}.png")
# A: end = frame at 2.4s; start = same page with no plane / diver
snap(2.4, "A_end")
op, osd, of = B.plane, B.skydiver, B.fig
B.plane = lambda *a, **k: None; B.skydiver = lambda *a, **k: {"hc": (0, 0)}; B.fig = lambda *a, **k: None
snap(2.4, "A_start")
B.plane, B.skydiver, B.fig = op, osd, of
# B: start = deflated castle, no POP text/puffs; end = frame at 39.45
def popclean(p, t, D):
    B.fall_world(p, B.T0("pop"), show_diver=False, hud=False, draw_castle=False)
    p.cx, p.cy = 540, 1460; B.castle(p, 560, 1460, 1.0, pop=1)
sv = L.SCENES["pop"]; L.SCENES["pop"] = popclean; snap(36.9, "B_start"); L.SCENES["pop"] = sv
snap(39.45, "B_end")
# C: start = shelves + diver, no assistant / spray; end = frame at 60.81
def smellclean(p, t, D):
    p.k = 1.0; L.ground(p); B.shelves(p, 5)
    L.fig(p, 470, 1460, 0.8, look=1, eyes="dot", legs=(1.35, -1.35), arms=((-0.9, 0.3), (0.9, -0.3)))
sv = L.SCENES["smell"]; L.SCENES["smell"] = smellclean; snap(59.7, "C_start"); L.SCENES["smell"] = sv
snap(60.81, "C_end")
# D: end card fully shown
snap(73.0, "D_start")
