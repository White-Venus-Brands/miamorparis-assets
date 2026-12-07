"""7 Dec 2026: 'real life' version of the Anahata Heart Chakra Candle reel, with no AI credits left anywhere.
Built only from the two real 4K lifestyle photos in Drive (Heart_4.jpg, Heart_5.jpg): slow camera moves inside the 4K frame,
the real flame animated (sway + stretch warp anchored at the wick), candlelight flicker on the scene, heat shimmer, film grain.
Captions, music and end text reuse build_chakra.py helpers. Same timeline as v1 so music.wav lines up (whoosh 15.95, chime 17.5).
usage: python3 build_real.py H5.jpg H4.jpg OUTDIR [stills t1,t2,..]"""
import sys, os, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

H5P, H4P, OUT = sys.argv[1], sys.argv[2], sys.argv[3].rstrip("/") + "/"
STILLS = sys.argv[4] if len(sys.argv) > 4 else None
sys.argv = [sys.argv[0], "/home/claude/work/chakra/seg", OUT]  # build_chakra reads these at import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_chakra as B
W, H, FPS, TOTAL = 1080, 1920, 25, 22.0
ss, back, cl = B.ss, B.back, B.cl

IMG = {"h5": cv2.cvtColor(cv2.imread(H5P), cv2.COLOR_BGR2RGB), "h4": cv2.cvtColor(cv2.imread(H4P), cv2.COLOR_BGR2RGB)}
# flame: centre x, tip y, base y (source px)
FL = {"h5": (2495, 1790, 2045), "h4": (2268, 1885, 2060)}
RNG = np.random.default_rng(11)
NOISE = [RNG.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]

def flick(t, ph=0.):
    return .55 * math.sin(2 * math.pi * 1.3 * t + ph) + .3 * math.sin(2 * math.pi * 3.7 * t + 1 + ph) + .15 * math.sin(2 * math.pi * 7.9 * t + 2 + ph)

def warp_flame(src, key, t):
    """return a copy-on-write patch replacement for the flame region"""
    fx, ftop, fbase = FL[key]; hgt = fbase - ftop
    x0, x1, y0, y1 = fx - 170, fx + 170, ftop - 160, fbase + 30
    patch = src[y0:y1, x0:x1].astype(np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    hb = np.clip((fbase - yy) / hgt, 0, 1.4)
    win = np.exp(-((xx - fx) / 75.) ** 2) * np.clip((y1 - yy) / 30., 0, 1)
    dx = 9.0 * flick(t) * hb ** 1.6 * win
    k = 1 + .05 * math.sin(2 * math.pi * 2.1 * t) + .03 * math.sin(2 * math.pi * 5.3 * t + .7)
    sy = fbase - (fbase - yy) / k
    sy = yy + (sy - yy) * np.clip(win * 1.4, 0, 1)
    out = cv2.remap(src, (xx - dx), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return (x0, y0), out

def shot(key, t, cx, cy, ch, shimmer=False):
    """crop height ch (source px) centred at (cx, cy); returns PIL RGBA 1080x1920 with animated flame and flicker"""
    src = IMG[key]; ch = min(ch, src.shape[0] - 2); cw = ch * W / H
    cx = min(max(cx, cw / 2 + 1), src.shape[1] - cw / 2 - 1); cy = min(max(cy, ch / 2 + 1), src.shape[0] - ch / 2 - 1)
    (px, py), patch = warp_flame(src, key, t)
    x0, y0 = cx - cw / 2, cy - ch / 2
    M = np.array([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]], np.float32)
    big = src.copy() if False else src
    # paste patch into a local view without copying the whole 4K frame
    sub_x0, sub_y0 = int(max(0, x0 - 4)), int(max(0, y0 - 4)); sub_x1, sub_y1 = int(min(src.shape[1], x0 + cw + 4)), int(min(src.shape[0], y0 + ch + 4))
    sub = src[sub_y0:sub_y1, sub_x0:sub_x1].copy()
    ph, pw = patch.shape[:2]; ax0, ay0 = px - sub_x0, py - sub_y0
    bx0, by0 = max(0, ax0), max(0, ay0); bx1, by1 = min(sub.shape[1], ax0 + pw), min(sub.shape[0], ay0 + ph)
    if bx1 > bx0 and by1 > by0: sub[by0:by1, bx0:bx1] = patch[by0 - ay0:by1 - ay0, bx0 - ax0:bx1 - ax0]
    M[0, 2] += sub_x0 * W / cw; M[1, 2] += sub_y0 * H / ch
    interp = cv2.INTER_AREA if ch > H else cv2.INTER_CUBIC
    img = cv2.warpAffine(sub, M, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # candlelight flicker, strongest near the flame
    fx, ftop, fbase = FL[key]; ox, oy = (fx - x0) * W / cw, ((ftop + fbase) / 2 - y0) * H / ch
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    sig = 900 * W / cw
    wgt = np.exp(-((xx - ox) ** 2 + (yy - oy) ** 2) / (2 * sig * sig))
    wgt = cv2.resize(wgt, (W, H))
    f = 1 + .035 * flick(t, .3) * (.35 + .65 * wgt)
    img *= f[..., None]; img[..., 2] *= 1 - .01 * flick(t, .3)
    if shimmer:  # heat haze above the tip
        tx, ty = ox, (ftop - y0) * H / ch; r = 260 * W / cw
        y0s, y1s = int(max(0, ty - 4 * r)), int(max(1, ty - .1 * r)); x0s, x1s = int(max(0, tx - r)), int(min(W, tx + r))
        if y1s > y0s + 2 and x1s > x0s + 2:
            yy2, xx2 = np.mgrid[y0s:y1s, x0s:x1s].astype(np.float32)
            m = np.exp(-((xx2 - tx) / (r * .45)) ** 2) * np.clip((yy2 - y0s) / (y1s - y0s), 0, 1)
            d = 2.2 * np.sin(yy2 / 11 + t * 14) * m
            img[y0s:y1s, x0s:x1s] = cv2.remap(img, xx2 + d, yy2, cv2.INTER_LINEAR)
    g = cv2.resize(NOISE[int(t * FPS) % 6], (W, H)) * 3.2
    img += g[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

def lerp(a, b, u): return a + (b - a) * u

def cap(im, words, t0, t1, t, y=1440, **k):
    """caption with a soft dark plate behind it so it reads on white wax or the label"""
    if t < t0: return
    a = ss((t - t0) / .25); pl = Image.new("RGBA", (W, H))
    ImageDraw.Draw(pl).rounded_rectangle((60, y - 120, W - 60, y + 120), 80, fill=(0, 0, 0, int(105 * a)))
    im.alpha_composite(pl.filter(ImageFilter.GaussianBlur(55))); B.caption(im, words, t0, t1, t, y=y, **k)

def frame(t):
    if t < 2.5:  # wide, slow push-in on the whole set
        u = ss(t / 2.5); im = shot("h5", t, lerp(2080, 2200, u), lerp(2150, 2200, u), lerp(4100, 3500, u))
        im.alpha_composite(B.VIG); cap(im, "Feel like your heart chakra is getting weak?".split(), .1, 2.35, t, y=1700)
    elif t < 5.5:  # tilt down from the leaves to the candle
        u = ss((t - 2.5) / 3); im = shot("h4", t, lerp(1500, 2050, u), lerp(1250, 2250, u), 2700)
        im.alpha_composite(B.VIG); cap(im, "Mix rose, lavender and chamomile".split(), 2.6, 4.9, t, y=420, colors=B.FLOWERS)
    elif t < 7.5:  # macro flame
        u = (t - 5.5) / 2; im = shot("h5", t, 2495, lerp(1950, 1930, u), lerp(1150, 950, u), shimmer=True)
        im.alpha_composite(B.VIG); cap(im, "and burn them. That's aromatherapy.".split(), 5.55, 7.2, t, y=330)
    elif t < 12.5:  # wax pool + flame, slow drift up, heat haze
        u = ss((t - 7.5) / 5); im = shot("h4", t, lerp(2240, 2290, u), lerp(2150, 1980, u), lerp(1500, 1300, u), shimmer=True)
        im.alpha_composite(B.VIG)
        if t < 10.1: cap(im, "Scent travels from your nose straight to your limbic system".split(), 7.6, 10.0, t)
        else: cap(im, "the part of your brain linked to emotion and memory".split(), 10.1, 12.3, t)
    elif t < 14.5:  # label, slow pan
        u = ss((t - 12.5) / 2); im = shot("h4", t, lerp(1950, 2150, u), 2550, 1700)
        im.alpha_composite(B.VIG); cap(im, "That's why so many people find these scents calming.".split(), 12.55, 14.3, t, y=330)
    elif t < 16.0:  # medium, candle + plant
        u = ss((t - 14.5) / 1.5); im = shot("h5", t, 2050, 2050, lerp(3000, 2800, u))
        im.alpha_composite(B.VIG); cap(im, "And that's exactly why we made the".split(), 14.55, 15.9, t, y=1700)
    elif t < 17.5:  # punch in to the label
        v = t - 16.0; p = back(v / .45); im = shot("h5", t, lerp(2050, 2300, cl(p)), lerp(2050, 2350, cl(p)), lerp(2800, 1650, p))
        dark = Image.new("RGBA", (W, H)); ImageDraw.Draw(dark).rectangle((0, 0, W, 520), fill=(0, 0, 0, 170))
        im.alpha_composite(dark.filter(ImageFilter.GaussianBlur(80))); im.alpha_composite(B.VIG)
        B.ctext(im, 260, "Anahata", B.BOD(100), B.GOLD2, ss((v - .25) / .3)); B.ctext(im, 375, "Heart Chakra Candle", B.BOD(84), B.IVORY, ss((v - .45) / .3))
        if v < .12: im.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 200, int(120 * (1 - v / .12)))))
    else:  # end: full set, darkened, logo + notes
        u = t - 17.5; im = shot("h5", t, 2150, lerp(2250, 2150, ss(u / 4.5)), lerp(3300, 3050, ss(u / 4.5)))
        sh = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(sh)
        d.rectangle((0, 0, W, 430), fill=(0, 0, 0, 170)); d.rectangle((0, 1330, W, H), fill=(0, 0, 0, 200))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(90))); im.alpha_composite(B.VIG)
        lw = 230; l = B.LOGO.resize((lw, int(B.LOGO.height * lw / B.LOGO.width)), Image.LANCZOS); a = ss(u / .5)
        l.putalpha(l.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(l, ((W - lw) // 2, 120))
        f = B.BOD(72); words = ["Rose", "·", "Lavender", "·", "Chamomile"]; cols = [B.ROSE, B.GOLD, B.LAV, B.GOLD, B.CHAM]
        d0 = ImageDraw.Draw(im); tw = sum(d0.textlength(w_ + " ", font=f) for w_ in words); x = (W - tw) / 2
        for i, (w_, c) in enumerate(zip(words, cols)):
            aa = ss((u - .3 - i * .18) / .3)
            if aa > 0:
                L = Image.new("RGBA", (W, H)); ImageDraw.Draw(L).text((x, 1500), w_, font=f, fill=c + (int(255 * aa),), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0, int(160 * aa))); im.alpha_composite(L)
            x += d0.textlength(w_ + " ", font=f)
        B.ctext(im, 1595, "all in one candle.", B.COR(64), B.IVORY, ss((u - 1.3) / .4))
        B.ctext(im, 1730, "ANAHATA HEART CHAKRA CANDLE", B.MS(34, "SemiBold"), B.GOLD, ss((u - 1.8) / .4))
        B.ctext(im, 1790, "miamorparis.in", B.MS(34, "Medium"), B.IVORY, ss((u - 2.1) / .4))
        if u < .15: im.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 200, int(140 * (1 - u / .15)))))
        if u > 4.0: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ss((u - 4.1) / .4)))))
    return im.convert("RGB")

if __name__ == "__main__":
    if STILLS:
        for s in STILLS.split(","): frame(float(s)).save(OUT + "r_%05.2f.jpg" % float(s), quality=88)
        sys.exit()
    n = int(TOTAL * FPS); tmp = OUT + "vr.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + "music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", OUT + "chakra_candle_real.mp4"], check=True)
    print("done")
