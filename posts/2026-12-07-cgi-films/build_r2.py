"""Reel 2 (7 Dec 2026): the dark red cut, starring Dë Rossa Oudh (black label, like the reference's black-label bottle).
Atelier silhouettes -> glint on a glass rim -> black label macro pan -> deep red liquid -> dark glass + amber ->
glowing amber shards -> bottles floating in a lattice -> label + cap macros -> Dë Rossa hero -> the range -> end card.
17.2 s on a 0.4 s grid.  usage: python3 build_r2.py OUTDIR [stills]"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cgi_lib import *
_a = sys.argv; sys.argv = [_a[0], _a[1]]; import build_r1 as R1; sys.argv = _a

OUT = sys.argv[1].rstrip("/") + "/"; STILLS = sys.argv[2] if len(sys.argv) > 2 else None
TOTAL = 17.2
CUTS = [0, 1.6, 3.2, 4.8, 6.0, 7.2, 8.4, 10.4, 11.2, 12.0, 13.6, 15.6, TOTAL]
RED = (1.06, .9, .86)
DUST = Particles(60, 21, size=(1, 3), vy=(30, 90), col=(235, 150, 120))
SPARK = Particles(22, 22, size=(3, 8), vy=(120, 260), col=(255, 190, 150))

def shards(cv, t, u):
    """glowing amber crystal shards drifting toward camera"""
    g = np.random.default_rng(31); lay = Image.new("RGBA", (W, H)); glow = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay); dg = ImageDraw.Draw(glow)
    for i in range(26):
        cx, cy = g.uniform(-100, W + 100), g.uniform(-100, H + 100); r = g.uniform(70, 260) * (1 + .25 * u); ang = g.uniform(0, 6.28) + t * g.uniform(-.2, .2)
        k = g.integers(5, 8); pts = [(cx + r * g.uniform(.6, 1) * math.cos(ang + j * 6.28 / k), cy + r * g.uniform(.6, 1) * math.sin(ang + j * 6.28 / k)) for j in range(k)]
        hot = g.uniform(.2, 1); col = (int(90 + 150 * hot), int(30 + 110 * hot), int(4 + 30 * hot))
        d.polygon(pts, fill=col + (int(70 + 90 * hot),), outline=(255, 214, 160, int(120 + 120 * hot))); dg.polygon(pts, fill=col + (110,))
        inner = [(cx + (x - cx) * .45, cy + (y - cy) * .45) for x, y in pts]; d.polygon(inner, fill=(255, 220, 160, int(60 * hot)))
        for j in range(2): d.line([pts[j], (cx, cy)], fill=(255, 220, 170, 120), width=2)
    cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40))); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2.2)))

def rim_glint(cv, u):
    """the lip of a glass bottle caught by a single pink-red light"""
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); w = 1050 * eo(u * 1.4); y = 1000 + 60 * u
    d.ellipse((540 - w / 2, y - 60, 540 + w / 2, y + 60), outline=(255, 120, 160, 240), width=9)
    d.ellipse((540 - w / 2.2, y - 10, 540 + w / 2.2, y + 18), outline=(255, 180, 200, 140), width=2)
    g = lay.filter(ImageFilter.GaussianBlur(18)); cv.alpha_composite(g); cv.alpha_composite(g); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))

def frame(t):
    k = max(i for i, c in enumerate(CUTS) if c <= t) if t < TOTAL else len(CUTS) - 2; u = t - CUTS[k]; d = CUTS[k + 1] - CUTS[k]
    if k == 0:
        cv = bg_atelier(t, (60, 18, 16), (6, 2, 2))
        for name, x, h, b in [("lita", 250, 680, 7), ("rossa", 540, 860, 3), ("moksha", 830, 700, 7)]:
            place(cv, name, x, 1520, h, shadow=False, blur=b, light=((1, .75, .7), .3, 1), rim=(1, .4, .35))
        DUST.draw(cv, t, .7); cv = zoomcrop(cv, 1.12 - .06 * ss(u / d), 540, 1150)
    elif k == 1:
        cv = Image.new("RGBA", (W, H), (4, 2, 3, 255)); rim_glint(cv, u / d)
    elif k == 2:  # black label macro, slow pan
        cv = bg_atelier(t, (40, 12, 12), (4, 1, 1)); h = 3300
        place(cv, "rossa", 540 + 220 - 440 * ss(u / d), 2180, h, shadow=False, rim=(1, .45, .4), light=((1.02, .92, .9), .95, 1.1))
        SPARK.draw(cv, t, .6)
    elif k == 3:
        cv = gold_waves(t, base=(150, 14, 24), hi=(255, 170, 170), dark=(20, 2, 4))
    elif k == 4:  # dark glass + amber reflections
        cv = bg_atelier(t, (50, 22, 8), (3, 1, 1)); place(cv, "moksha", 540 - 120 * ss(u / d), 1700, 3000, shadow=False, rim=(1, .55, .2), light=((1.05, .85, .6), .55, 1.2))
    elif k == 5:
        cv = gold_waves(t * 1.3, base=(196, 104, 22), hi=(255, 226, 170), dark=(16, 6, 1), freq=1.6); SPARK.draw(cv, t, .8); cv = zoomcrop(cv, 1 + .08 * u / d)
    elif k == 6:  # bottles floating in a red-gold lattice
        cv = bg_lattice(t, (56, 14, 12), (200, 150, 96), zoom=1.05, drift=(10, -12))
        place_free(cv, "flora", 540 - 220 * ss(u / 1.0) * 0, 900 + 16 * math.sin(t * 2), 640 + 200 * ss(u / d), rot=2 * math.sin(t))
        if u > 1.0:
            v = (u - 1.0) / 1.0; place_free(cv, "lita", 540, 980, 300 + 520 * eo(v), alpha=cl(v * 3), blur=5 * (1 - eo(v)))
        DUST.draw(cv, t, .6)
    elif k == 7:  # label macro, amber
        cv = bg_atelier(t, (60, 30, 8), (4, 2, 1)); place(cv, "flora", 600 - 80 * ss(u / d), 1500, 2300, shadow=False, rim=(1, .55, .2), light=((1.05, .9, .7), .8, 1.15))
    elif k == 8:  # black cap macro
        cv = bg_atelier(t, (36, 10, 10), (3, 1, 1)); place(cv, "moksha", 540, 4300 - 120 * ss(u / d), 4200, shadow=False, rim=(1, .45, .35), light=((1, .9, .9), .7, 1.1))
    elif k == 9:  # hero on a pedestal
        cv = bg_atelier(t, (70, 18, 18), (5, 1, 1)); z = 1.25 - .25 * ss(u / d)
        pedestal(cv, 540, 1380, 520, 560, col=(120, 28, 30)); place(cv, "rossa", 540, 1390, 1000, rim=(1, .45, .4), light=((1.02, .95, .95), 1, 1.05))
        SPARK.draw(cv, t, .7); stars(cv, t, 41, 6, (300, 500, 780, 1400)); cv = zoomcrop(cv, z, 540, 1000)
    elif k == 10:
        cv = bg_stage(t, (110, 46, 40), (120, 56, 44)); R1.lineup(cv, t, u, ((110, 30, 32), (128, 36, 38))); DUST.draw(cv, t, .7)
        cv = zoomcrop(cv, 1.22 - .22 * ss(u / d), 540, 1000)
    else:
        cv = endcard(t, u, sub="DË ROSSA OUDH  ·  EXTRAIT DE PARFUM")
    if k < len(CUTS) - 2: cv = grade(cv, RED, .7, 3.5, t, lift=2).convert("RGBA")
    flash(cv, u, .08, col=(255, 200, 200), a=70)
    if t > TOTAL - .5: fade_black(cv, (t - TOTAL + .5) / .5)
    return cv.convert("RGB")

def music(path):
    """dark and slow: A minor drone, low pulse every beat (0.8 s), sparse minor plucks, booms on the cuts"""
    N = int(TOTAL * SR); t = np.arange(N) / SR; L = np.zeros(N); Rr = np.zeros(N); rng = np.random.default_rng(8)
    for m, a in [(33, .16), (45, .1), (52, .06), (57, .04), (60, .03)]:
        f = note(m); w = np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.003 * t + 1); env = np.minimum(1, t / 1.5)
        L += w * a * env * (1 + .2 * np.sin(t * .7)); Rr += w * a * env * (1 + .2 * np.sin(t * .7 + 1))
    for j in range(int(TOTAL / .8)):
        s0 = j * .8; i0 = int(s0 * SR); n = int(.5 * SR); tt = np.arange(min(n, N - i0)) / SR
        p = np.sin(2 * np.pi * (44 + 20 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 7) * (.22 if j % 2 == 0 else .12); L[i0:i0 + len(tt)] += p; Rr[i0:i0 + len(tt)] += p
    for j, m in enumerate([69, 72, 76, 74, 72, 69, 67, 69, 72, 76, 79, 76, 74, 72, 71, 69, 64, 69, 72, 69]):
        s0 = 1.6 + j * .8
        if s0 > TOTAL - 2: break
        i0 = int(s0 * SR); i1 = min(N, i0 + int(2 * SR)); tt = t[i0:i1] - s0; f = note(m)
        w = (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * 3 * f * tt) * np.exp(-tt * 8)) * np.exp(-tt * 2.2) * .07; L[i0:i1] += w * .8; Rr[i0:i1] += w
    for c in CUTS[1:-1]:
        i0 = int(c * SR); n = int(1.5 * SR); tt = np.arange(min(n, N - i0)) / SR
        boom = np.sin(2 * np.pi * (36 + 40 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 2.5) * .35
        sh = rng.standard_normal(len(tt)); sh = sh - lp1(sh, .2); sh *= np.exp(-tt * 9) * .06; L[i0:i0 + len(tt)] += boom + sh; Rr[i0:i0 + len(tt)] += boom + sh
    x = np.stack([L, Rr], 1); fade = np.minimum(1, np.minimum(t / .3, (TOTAL - t) / 1.5))[:, None]; write_wav(path, x * fade)

if __name__ == "__main__":
    if STILLS:
        for s in STILLS.split(","): frame(float(s)).save(OUT + "r2_%05.2f.jpg" % float(s), quality=88)
        sys.exit()
    music(OUT + "r2.wav"); n = int(TOTAL * FPS); tmp = OUT + "r2v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + "r2.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", OUT + "derossa_dark.mp4"], check=True)
    print("done")
