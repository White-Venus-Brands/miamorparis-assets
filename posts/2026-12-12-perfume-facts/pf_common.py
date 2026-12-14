# Shared bits for Perfume Facts episodes (playbook: send-trigger scene etc.)
import math, random
from story_lib import *
from build_riya import eout

def phone(p, cx, cy, w=420, h=760):
    p.rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 56, 8, INK, WHITE)
    p.rrect(cx - 60, cy - h / 2 + 22, cx + 60, cy - h / 2 + 44, 11, 0, None, INK)

def avatar(p, x, y, r, acc=None):
    p.circle((x, y), r, 5, INK, fill=(240, 232, 216))
    p.dot((x - r * 0.3, y - r * 0.1), r * 0.09); p.dot((x + r * 0.3, y - r * 0.1), r * 0.09)
    p.line([(x - r * 0.25, y + r * 0.3), (x, y + r * 0.42), (x + r * 0.25, y + r * 0.3)], 3)
    if acc == "bun": p.dot((x, y - r * 1.05), r * 0.35)

def plane(p, x, y, s=1.0, a=255):
    pts = [(x - 40 * s, y + 10 * s), (x + 46 * s, y - 30 * s), (x - 6 * s, y + 34 * s), (x - 10 * s, y + 14 * s)]
    p.poly(pts, fill=WHITE + (a,), col=INK + (a,), w=5)
    p.line([(x + 46 * s, y - 30 * s), (x - 10 * s, y + 14 * s)], 4, INK + (a,))

def send_scene(p, t, D, label, sub=None):
    """Share sheet: 'Send to' row, one friend gets picked, paper plane flies off."""
    p.cx, p.cy, p.k = 540, 1180, 1.0
    phone(p, 540, 1180)
    p.text((540, 900), "Send to", lambda s: MON(s, "Bold"), 38, INK)
    xs = [390, 540, 690]
    pick = 1
    for i, x in enumerate(xs):
        u = eob(min(1, max(0, (t - 0.15 * i) / 0.3)))
        if u <= 0: continue
        r = 58 * u
        sel = i == pick and t > 1.0
        if sel: p.circle((x, 1040), r + 14, 6, GOLD)
        avatar(p, x, 1040, r, acc="bun" if i == pick else None)
    if t > 1.0:
        u = ss((t - 1.0) / 0.3)
        p.rrect(340, 1150, 740, 1250, 22, 5, INK, (248, 240, 222))
        p.text((540, 1200), label, lambda s: MON(s, "SemiBold"), 32, INK + (int(255 * u),))
    if t > 1.6:
        q = min(1, (t - 1.6) / 0.25); press = 1 - 0.08 * math.sin(q * math.pi)
        p.rrect(540 - 150 * press, 1300 - 46 * press, 540 + 150 * press, 1300 + 46 * press, 46, 0, None, GOLD)
        p.text((540, 1300), "SEND", lambda s: MON(s, "ExtraBold"), 40 * press, WHITE)
    if t > 1.9:
        q = eout((t - 1.9) / 0.9)
        plane(p, lerp(560, 980, q), lerp(1300, 760, q), 1.2, int(255 * (1 - max(0, q - 0.7) / 0.3)))
    if sub and t > 2.4:
        p.text((540, 1640), sub, BOD, 44, LINE2 + (int(255 * ss((t - 2.4) / 0.3)),))
