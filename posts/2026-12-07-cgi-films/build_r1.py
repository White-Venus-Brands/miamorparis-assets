"""Reel 1 (7 Dec 2026): 'The Collection' gold film, rebuilt shot for shot after a luxury-house collection reel,
with Mi Amor Paris bottles: atelier -> stage -> hero on golden sand with glitter -> label macro -> golden liquid ->
amber drip -> lit candle -> gold dust over lattice -> label macro -> bottles floating in a lattice -> cap macro ->
the whole range on pedestals -> end card. 27.2 s, cuts on a 0.4 s grid (75 bpm half-beats).
usage: python3 build_r1.py OUTDIR [stills t1,t2,..]"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cgi_lib import *

OUT = sys.argv[1].rstrip("/") + "/"; STILLS = sys.argv[2] if len(sys.argv) > 2 else None
TOTAL = 27.2
CUTS = [0, 2.0, 3.2, 4.8, 6.4, 7.6, 9.6, 11.2, 12.8, 14.4, 15.6, 18.0, 19.2, 24.0, TOTAL]
G_BACK = Particles(70, 1, size=(1, 3), vy=(40, 110), col=(230, 190, 120))
G_FRONT = Particles(26, 2, size=(4, 10), vy=(160, 320), col=(255, 222, 160))
G_MID = Particles(120, 3, size=(1.5, 4), vy=(90, 200), col=(250, 214, 150))
WARM = (1.05, .98, .86)
CANDLE_FLAME = (.682, .242)

def candle_glow(cv, cx, by, h, t):
    s = sized("candle", h); fx = cx - s.width / 2 + s.width * CANDLE_FLAME[0]; fy = by - h + h * CANDLE_FLAME[1]
    f = 1 + .08 * math.sin(t * 17) + .05 * math.sin(t * 29 + 1)
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    d.ellipse((fx - h * .5 * f, fy - h * .55 * f, fx + h * .5 * f, fy + h * .4 * f), fill=(255, 170, 80, 60))
    d.ellipse((fx - h * .07 * f, fy - h * .12 * f, fx + h * .07 * f, fy + h * .06 * f), fill=(255, 226, 160, 140))
    cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(h * .06)))

def gold_sweep(cv, u, seed=7, n=420):
    """a gust of gold dust sweeping across the frame on a curve"""
    g = np.random.default_rng(seed); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    off = g.uniform(0, .45, n); spread = g.normal(0, 1, n); sz = g.uniform(1, 4.5, n) ** 1.2
    for i in range(n):
        v = (u - off[i]) / .7
        if v < 0 or v > 1.2: continue
        x = -100 + 1300 * v; y = 1500 - 900 * v + 260 * math.sin(v * 3.2) + spread[i] * 90 * (1 + v)
        a = int(255 * min(1, (1.2 - v) * 2) * .9); s = sz[i]
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 214, 140, a))
    glow = lay.filter(ImageFilter.GaussianBlur(7)); cv.alpha_composite(glow); cv.alpha_composite(lay)

def lineup(cv, t, u, pc=((176, 128, 76), (190, 140, 86))):
    """the range on stacked pedestals, two tiers"""
    back = [("flora", 230, 620, 560), ("moksha", 440, 560, 560), ("missaqua", 650, 600, 560), ("mraqua", 860, 590, 560)]
    front = [("rossa", 180, 640, 1080), ("lita", 420, 600, 1080), ("candle", 690, 360, 1080), ("flora", 930, 500, 1080)]
    for name, x, h, top in back:
        pedestal(cv, x, top + 20, 200, 300, col=pc[0]); place(cv, name, x, top + 30, h * .55, shadow=True, light=((1.02, .96, .86), .82, 1), rim=(1, .7, .35))
    for name, x, h, top in front:
        if name == "flora": continue
        pedestal(cv, x, top + 30, 240 if name != "candle" else 330, 520, col=pc[1])
        place(cv, name, x, top + 40, h * .62, shadow=True, light=((1.02, .97, .9), .95, 1), rim=(1, .7, .35))
        if name == "candle": candle_glow(cv, x, top + 40, h * .62, t)

def frame(t):
    k = max(i for i, c in enumerate(CUTS) if c <= t) if t < TOTAL else len(CUTS) - 2; u = t - CUTS[k]; d = CUTS[k + 1] - CUTS[k]
    if k == 0:  # dark atelier, silhouettes of the range, gold dust
        cv = bg_atelier(t)
        for name, x, h, b in [("moksha", 260, 700, 6), ("lita", 540, 820, 3), ("rossa", 820, 760, 6)]:
            place(cv, name, x, 1500, h, shadow=False, blur=b, light=((1, .9, .75), .35, 1), rim=(1, .75, .4))
        G_BACK.draw(cv, t, .8); cv = zoomcrop(cv, 1.12 - .06 * ss(u / d), 540, 1150)
    elif k == 1:  # stage, wide
        cv = bg_stage(t)
        place(cv, "flora", 250, 1480, 330, blur=5, reflect=None, light=((1, .95, .85), .8, 1))
        place(cv, "moksha", 840, 1480, 380, blur=5, light=((1, .95, .85), .8, 1))
        place(cv, "lita", 540, 1500, 500, rim=(1, .75, .4)); G_MID.draw(cv, t, .7)
    elif k == 2:  # hero on golden sand, glitter falling, push in
        cv = bg_stage(t); h = 900 + 180 * ss(u / d)
        place(cv, "lita", 540, 1560, h, rim=(1, .75, .4)); G_BACK.draw(cv, t); G_MID.draw(cv, t)
        stars(cv, t, 11, 8, (300, 700, 780, 1500)); G_FRONT.draw(cv, t, .9)
    elif k == 3:  # label macro + glitter in front
        cv = bg_stage(t).filter(ImageFilter.GaussianBlur(10)); h = 2350; by = 1635 + 140 - 140 * ss(u / d)
        place(cv, "lita", 540, by, h, shadow=False, rim=(1, .75, .4))
        G_MID.draw(cv, t * 1.2, 1.0); stars(cv, t, 12, 10, (100, 400, 980, 1700), (18, 44)); G_FRONT.draw(cv, t, 1.0)
        cv = dof_blur(cv.convert("RGB"), 1000, 520, 9).convert("RGBA")
    elif k == 4:  # golden liquid
        cv = gold_waves(t); stars(cv, t, 13, 6, (0, 0, W, H), (14, 36))
    elif k == 5:  # amber bottle macro with a drip running down the glass
        cv = bg_atelier(t, (90, 54, 20)); h = 2100
        place(cv, "flora", 560 - 40 * ss(u / d), 2050, h, shadow=False, rim=(1, .7, .3), light=((1.03, .96, .82), 1.0, 1.05))
        drip(cv, 235 - 40 * ss(u / d), 690, ss((u - .2) / 1.5), 640, 28); G_MID.draw(cv, t, .5)
        cv = zoomcrop(cv, 1.0 + .05 * ss(u / d))
    elif k == 6:  # lit candle on a pedestal
        cv = bg_atelier(t, (64, 38, 18)); h = 640 + 120 * ss(u / d)
        pedestal(cv, 560, 1320, 620, 700, col=(160, 112, 64)); place(cv, "candle", 600, 1330, h, rim=(1, .7, .35)); candle_glow(cv, 600, 1330, h, t)
        G_BACK.draw(cv, t, .6)
    elif k == 7:  # gold dust sweeping over the lattice
        cv = bg_lattice(t, (52, 30, 12), zoom=1.3, drift=(-30, 20)); gold_sweep(cv, u / d * 1.1)
        cv = zoomcrop(cv, 1.0 + .06 * u)
    elif k == 8:  # label macro with gold dust swirling
        cv = bg_atelier(t, (80, 50, 22)).filter(ImageFilter.GaussianBlur(6))
        place(cv, "moksha", 540 + 60 - 120 * ss(u / d), 1900, 1900, shadow=False, rim=(1, .7, .35), light=((1.02, .96, .85), 1, 1.05))
        gold_sweep(cv, .35 + u / d * .8, seed=9, n=300); G_FRONT.draw(cv, t, .7)
    elif k == 9:  # a bottle floating in the lattice
        cv = bg_lattice(t, zoom=1.0, drift=(10, -10)); bob = 14 * math.sin(t * 2.2)
        place(cv, "rossa", 540, 1360 + bob, 760, rot=3 * math.sin(t * 1.4), shadow=False, rim=(1, .6, .3)); G_BACK.draw(cv, t, .6)
    elif k == 10:  # two bottles fly in from the depth of the lattice
        cv = bg_lattice(t, zoom=1.15, drift=(-15, 0))
        for i, name in enumerate(["missaqua", "mraqua"]):
            v = (u - i * 1.15 + .4) / 1.2
            if i == 1: v = min(v, 1.0)
            if 0 <= v <= 1.15:
                z = .25 + .9 * eo(v); a = cl(v * 4); place_free(cv, name, 540 + (180 if i else -180) * (1 - eo(v)), 960, 1100 * z, rot=4 * (1 - v), alpha=a, blur=6 * (1 - eo(v)))
        G_BACK.draw(cv, t, .6)
    elif k == 11:  # black cap macro
        cv = bg_atelier(t, (40, 24, 12)); place(cv, "moksha", 540, 4300 - 160 * ss(u / d), 4200, shadow=False, rim=(1, .7, .35))
        stars(cv, t, 14, 4, (200, 300, 880, 1200), (20, 50))
    elif k == 12:  # the range on pedestals, slow pull out
        cv = bg_stage(t, (150, 108, 66), (170, 128, 80)); lineup(cv, t, u); G_BACK.draw(cv, t, .7); stars(cv, t, 15, 8, (60, 300, 1020, 1700))
        cv = zoomcrop(cv, 1.28 - .28 * ss(u / d), 540, 1000)
    else:
        cv = endcard(t, u)
    if k < len(CUTS) - 2: cv = grade(cv, WARM, .6, 3.5, t).convert("RGBA")
    flash(cv, u, .1, a=90)
    if t > TOTAL - .5: fade_black(cv, (t - TOTAL + .5) / .5)
    return cv.convert("RGB")

def music(path):
    """warm luxe bed, 75 bpm: soft strings pad, harp-like arpeggio, low swells and shimmer hits on the cuts"""
    N = int(TOTAL * SR); t = np.arange(N) / SR; L = np.zeros(N); Rr = np.zeros(N); rng = np.random.default_rng(5)
    CH = [[50, 57, 62, 65, 69], [46, 53, 58, 62, 65], [43, 50, 55, 58, 62], [45, 52, 57, 61, 64]]  # Dm Bb Gm A
    bar = 3.2
    for k in range(int(TOTAL / bar) + 1):
        c = CH[k % 4]; s0 = k * bar; i0 = int(s0 * SR); i1 = min(N, int((s0 + bar + 1.2) * SR)); tt = t[i0:i1] - s0
        env = np.minimum(1, tt / 1.0) * np.minimum(1, np.maximum(0, (bar + 1.2 - tt) / 1.4))
        for m in c:
            f = note(m); w = sum(np.sin(2 * np.pi * f * (1 + dt) * tt + ph) for dt, ph in [(-.003, 0), (.002, 1), (.0045, 2)]) / 3
            w += .25 * np.sin(2 * np.pi * 2 * f * tt); L[i0:i1] += w * env * .05; Rr[i0:i1] += w * env * .05
    for j in range(int(TOTAL / .2)):  # harp 16ths
        s0 = j * .2; c = CH[int(s0 // bar) % 4]; m = c[[0, 2, 4, 3, 1, 3, 2, 4][j % 8]] + 12
        if s0 > TOTAL - 3.4 or s0 < 1.6: continue
        i0 = int(s0 * SR); i1 = min(N, i0 + int(1.4 * SR)); tt = t[i0:i1] - s0; f = note(m)
        w = (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6)) * np.exp(-tt * 3.2) * np.minimum(1, tt / .003)
        pan = .5 + .35 * math.sin(j); L[i0:i1] += w * .03 * (1 - pan) * 2; Rr[i0:i1] += w * .03 * pan * 2
    for c in CUTS[1:-1]:  # low swell + shimmer on each cut
        i0 = int(c * SR); n = int(1.2 * SR); tt = np.arange(min(n, N - i0)) / SR
        boom = np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 3.5) * .25
        sh = rng.standard_normal(len(tt)); sh = sh - lp1(sh, .3); sh *= np.exp(-tt * 5) * .05
        L[i0:i0 + len(tt)] += boom + sh; Rr[i0:i0 + len(tt)] += boom + sh * .8
    x = np.stack([L, Rr], 1); fade = np.minimum(1, np.minimum(t / .3, (TOTAL - t) / 1.5))[:, None]; write_wav(path, x * fade)

if __name__ == "__main__":
    if STILLS:
        for s in STILLS.split(","): frame(float(s)).save(OUT + "r1_%05.2f.jpg" % float(s), quality=88)
        sys.exit()
    music(OUT + "r1.wav"); n = int(TOTAL * FPS); tmp = OUT + "r1v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + "r1.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", OUT + "collection_gold.mp4"], check=True)
    print("done")
