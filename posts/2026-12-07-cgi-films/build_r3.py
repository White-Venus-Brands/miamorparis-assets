"""Reel 3 (7 Dec 2026): Mr Aqua in the rain, rebuilt after an 'elixir' notes film.
Dark stage -> spotlight + rain + splashes -> water drops running down the label -> an orange half lands, then the
citrus bursts around the bottle (orange, lemon, leaves, juice) -> aqua mist with citrus flying -> leafy macro of the
base -> final still life of the notes around the bottle -> logo.  14 s.
Mr Aqua notes (Shopify): lime, orange, sea notes, white musk, oakmoss. Citrus pieces are cut from Tannay's own photos.
usage: python3 build_r3.py OUTDIR [stills]"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cgi_lib import *

OUT = sys.argv[1].rstrip("/") + "/"; STILLS = sys.argv[2] if len(sys.argv) > 2 else None
TOTAL = 14.0
CUTS = [0, 1.2, 2.4, 4.4, 5.2, 7.2, 8.8, 10.0, 12.0, TOTAL]
COOL = (.95, 1.0, 1.06)
FLOOR = 1420

def drops(cv, t, seed=5, n=60, area=(80, 200, 1000, 1800), slide=True):
    """water drops on glass: dark lower rim, bright highlight, a few sliding with trails"""
    g = np.random.default_rng(seed); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for i in range(n):
        x, y = g.uniform(area[0], area[2]), g.uniform(area[1], area[3]); r = g.uniform(5, 22); sl = slide and g.uniform() < .3
        if sl:
            sp = g.uniform(60, 220); y0 = y; y = y + (sp * t) % (area[3] - area[1]); d.line((x, y0 if y > y0 else area[1], x, y), fill=(220, 235, 250, 40), width=int(r * .7))
        d.ellipse((x - r, y - r * 1.1, x + r, y + r * 1.1), fill=(160, 190, 210, 50), outline=(30, 40, 50, 120), width=2)
        d.ellipse((x - r * .45, y - r * .7, x - r * .05, y - r * .25), fill=(255, 255, 255, 210))
        d.arc((x - r * .8, y - r * .5, x + r * .8, y + r * 1.0), 20, 160, fill=(255, 255, 255, 90), width=2)
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(.7)))

def mist(cv, t, a=1., col=(120, 170, 180), seed=3):
    g = np.random.default_rng(seed); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for i in range(30):
        x, y = g.uniform(-100, W + 100), g.uniform(700, 1700); r = g.uniform(120, 340); vx = g.uniform(-40, 40); vy = g.uniform(-60, -10)
        x += vx * t; y += vy * t; d.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=col + (int(g.uniform(20, 55) * a),))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(60)))

# flying citrus for the burst: (sprite, start xy, velocity xy, spin, size)
_rng = np.random.default_rng(17)
FLY = []
for i in range(16):
    kind = ["orange", "lemon", "sprig", "orange"][i % 4]; ang = _rng.uniform(-math.pi, 0) if i % 3 else _rng.uniform(0, math.pi)
    sp = _rng.uniform(380, 900); FLY.append((kind, (540 + _rng.normal(0, 40), 1150 + _rng.normal(0, 40)), (math.cos(ang) * sp, math.sin(ang) * sp * .8 - 150),
                                             _rng.uniform(-160, 160), _rng.uniform(140, 330) * (1.4 if kind == "sprig" else 1)))
JUICE = Particles(90, 41, xr=(300, 780), yr=(900, 1400), size=(2, 7), vy=(-260, 260), vx=(-520, 520), col=(255, 190, 90), twinkle=False)

def burst(cv, u, depth="front"):
    for j, (kind, (x0, y0), (vx, vy), spin, sz) in enumerate(FLY):
        front = j % 2 == 0
        if (depth == "front") != front: continue
        x = x0 + vx * u; y = y0 + vy * u + 320 * u * u; s = sz * (1 + (.5 if front else -.25) * u)
        place_free(cv, kind, x, y, s, rot=spin * u, blur=(3 if front else 1.5) + 4 * cl(1 - u * 3), light=((1.0, .98, .95), .95 if front else .7, 1))

def still_life(cv, t, z=1.0):
    items = [("orange", 250, 1440, 330, -10), ("lemon", 850, 1430, 280, 0), ("orange", 820, 1520, 250, 25), ("sprig", 170, 1330, 420, 30),
             ("sprig", 930, 1300, 380, -40), ("lemon", 330, 1530, 200, 15)]
    for kind, x, y, s, r in items[:3]:
        place_free(cv, kind, x, y - 60, s * .85, rot=r, light=((1, .97, .93), .7, 1), blur=1.2)
    place(cv, "mraqua", 540, FLOOR + 40, 900, reflect=.35, rim=(.6, .8, 1), light=((.98, 1, 1.03), 1, 1.05))
    for kind, x, y, s, r in items[3:]:
        place_free(cv, kind, x, y, s, rot=r, light=((1, .97, .93), .9, 1))

def frame(t):
    k = max(i for i, c in enumerate(CUTS) if c <= t) if t < TOTAL else len(CUTS) - 2; u = t - CUTS[k]; d = CUTS[k + 1] - CUTS[k]
    if k == 0:  # dark: bottle barely lit
        cv = bg_rain(t); place(cv, "mraqua", 540, FLOOR, 520, reflect=.3, light=((.9, .95, 1.05), .35 + .25 * ss(u / d), 1))
        cv.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(150 * (1 - ss(u / d))))))
    elif k == 1:  # light on, rain starts
        cv = bg_rain(t); place(cv, "mraqua", 540, FLOOR, 520 + 60 * ss(u / d), reflect=.35, rim=(.6, .8, 1), light=((.95, 1, 1.05), .9, 1.05))
        rain(cv, t, 1, int(80 + 160 * u / d), .9); splashes(cv, t, 2, FLOOR, 18, (200, 880), alpha=u / d)
    elif k == 2:  # drops running down the label
        cv = bg_rain(t).filter(ImageFilter.GaussianBlur(8)); place(cv, "mraqua", 540, 2150 - 140 * ss(u / d), 3000, shadow=False, rim=(.6, .8, 1), light=((.95, 1, 1.05), .85, 1.1))
        drops(cv, t, 5, 70, (60, 0, 1020, 1920)); rain(cv, t, 3, 60, .5)
    elif k == 3:  # an orange half lands beside the bottle
        cv = bg_rain(t); place(cv, "mraqua", 640, FLOOR, 760, reflect=.3, blur=5, light=((.95, 1, 1.05), .6, 1))
        y = lerp(-300, 1180, eo(u / .45)); place_free(cv, "orange", 470, y, 560, rot=-20 + 30 * eo(u / .45), light=((1, .98, .95), 1, 1.05))
        rain(cv, t, 4, 140, .7)
    elif k == 4:  # citrus bursts around the bottle
        cv = bg_rain(t); burst(cv, u / d * 1.3, "back"); place(cv, "mraqua", 540, FLOOR, 720 + 60 * ss(u / d), reflect=.3, rim=(1, .7, .4), light=((1, .98, .95), .9, 1.05))
        JUICE.draw(cv, u * .9, cl(1 - u / d)); burst(cv, u / d * 1.3, "front"); rain(cv, t, 5, 100, .6)
        flash(cv, u, .12, col=(255, 210, 150), a=120)
    elif k == 5:  # aqua mist, citrus drifting
        cv = bg_rain(t); mist(cv, t, .9); place(cv, "mraqua", 540, FLOOR, 820, reflect=.3, rim=(.6, .8, 1), light=((.95, 1, 1.05), .95, 1.05))
        for j, (kind, x, y, s, sp) in enumerate([("sprig", 200, 700, 380, 40), ("lemon", 880, 820, 260, -30), ("orange", 160, 1250, 240, 25), ("sprig", 900, 1300, 340, -50), ("lemon", 300, 450, 180, 60)]):
            place_free(cv, kind, x + 30 * math.sin(t + j), y - 40 * u, s, rot=sp * u * .6, blur=1.5 if j % 2 else 4, light=((1, .98, .95), .85, 1))
        mist(cv, t + 3, .5, seed=8); rain(cv, t, 6, 70, .4)
    elif k == 6:  # base macro with leaves and a warm glow underneath
        cv = bg_rain(t); g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).ellipse((140, 1450, 940, 1900), fill=(255, 160, 70, 120)); cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
        place(cv, "mraqua", 540, 1650, 2600, shadow=False, rim=(1, .7, .4), light=((1, .98, .96), .95, 1.05))
        for x, y, s, r in [(140, 1600, 600, 35), (960, 1560, 560, -35), (330, 1780, 420, 10), (800, 1800, 460, -15)]:
            place_free(cv, "sprig", x, y, s, rot=r + 6 * math.sin(t * 1.5), light=((1, 1, .95), .85, 1))
        cv = zoomcrop(cv, 1.0 + .05 * u / d)
    elif k == 7:  # final still life
        cv = bg_rain(t); still_life(cv, t); rain(cv, t, 7, 60, .35); splashes(cv, t, 8, FLOOR, 10, (120, 960), alpha=.6)
        cv = zoomcrop(cv, 1.12 - .1 * ss(u / d), 540, 1150)
    else:  # logo over the darkened still life
        cv = bg_rain(t); still_life(cv, t); cv = zoomcrop(cv, 1.02, 540, 1150)
        cv.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(200 * ss(u / .6)))))
        lw = 220; l = sized("logo", int(sprite("logo").height * lw / sprite("logo").width)); a = ss((u - .3) / .5)
        l2 = l.copy(); l2.putalpha(l.getchannel("A").point(lambda v: int(v * a))); cv.alpha_composite(l2, ((W - l.width) // 2, 700))
        ctext(cv, 980, "MR AQUA", COR(96, "SemiBold"), IVORY, ss((u - .5) / .5), spacing=14)
        ctext(cv, 1070, "EXTRAIT DE PARFUM", MS(30, "Medium"), GOLD, ss((u - .75) / .5), spacing=10)
        ctext(cv, 1700, "miamorparis.in", MS(30), IVORY, ss((u - 1.0) / .5) * .8)
    cv = grade(cv, COOL, .65, 4, t, lift=3).convert("RGBA")
    flash(cv, u, .07, col=(220, 235, 255), a=60)
    if t > TOTAL - .4: fade_black(cv, (t - TOTAL + .4) / .4)
    return cv.convert("RGB")

def music(path):
    """rain bed + dark pulse, riser into the burst at 5.2 s, impact, low synth bass under the still life"""
    N = int(TOTAL * SR); t = np.arange(N) / SR; rng = np.random.default_rng(12)
    rn = rng.standard_normal((N, 2)); rn = lp1(rn, .35) - lp1(rn, .02); rainv = np.clip((t - 1.0) / .8, 0, 1) * .12; x = rn * rainv[:, None]
    for m, a in [(29, .18), (41, .08), (48, .04)]:
        f = note(m); x += (np.sin(2 * np.pi * f * t) * a * np.minimum(1, t / 1.2))[:, None]
    for j in range(int(TOTAL / .8)):
        s0 = j * .8; i0 = int(s0 * SR); n = int(.4 * SR); tt = np.arange(min(n, N - i0)) / SR
        p = np.sin(2 * np.pi * (50 + 30 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 9) * .3; x[i0:i0 + len(tt)] += p[:, None]
    i0 = int(3.6 * SR); i1 = int(5.2 * SR); tt = np.arange(i1 - i0) / SR; ns = rng.standard_normal(len(tt)); ns = ns - lp1(ns, .1)
    x[i0:i1] += (ns * (tt / tt[-1]) ** 2 * .25)[:, None]
    for c, a in [(5.2, .9), (2.4, .4), (7.2, .4), (10.0, .5), (12.0, .4)]:
        i0 = int(c * SR); n = int(1.6 * SR); tt = np.arange(min(n, N - i0)) / SR
        b = np.sin(2 * np.pi * (34 + 60 * np.exp(-tt * 9)) * tt) * np.exp(-tt * 2.2) * a * .6; x[i0:i0 + len(tt)] += b[:, None]
    for j, m in enumerate([62, 65, 69, 67, 65, 62, 60, 62]):
        s0 = 5.2 + j * .8; i0 = int(s0 * SR); i1 = min(N, i0 + int(1.6 * SR)); tt = t[i0:i1] - s0
        w = np.sin(2 * np.pi * note(m) * tt) * np.exp(-tt * 2.5) * .06; x[i0:i1, 0] += w; x[i0:i1, 1] += w * .8
    fade = np.minimum(1, np.minimum(t / .2, (TOTAL - t) / 1.2))[:, None]; write_wav(path, x * fade)

if __name__ == "__main__":
    if STILLS:
        for s in STILLS.split(","): frame(float(s)).save(OUT + "r3_%05.2f.jpg" % float(s), quality=88)
        sys.exit()
    music(OUT + "r3.wav"); n = int(TOTAL * FPS); tmp = OUT + "r3v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + "r3.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", OUT + "mraqua_rain.mp4"], check=True)
    print("done")
