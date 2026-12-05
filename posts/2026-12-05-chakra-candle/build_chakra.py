"""5 Dec 2026: Anahata Heart Chakra Candle reel, version built from Tannay's old selfie clips (no voiceover yet).
The real candle (Drive studio photos Heart_1 / Heart_3) is tracked onto the warehouse shelves behind him and
gets closer every shot, then slides to the front. Middle: hand-drawn nose -> olfactory bulb -> limbic animation.
Notes from the Shopify listing: Rose, Lavender, Chamomile. No health claims.
usage: python3 build_chakra.py SEGDIR OUTDIR   (SEGDIR holds A/B/C/E/F frame dirs, *_m masks, *_track.json)"""
import sys, json, math, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SEG = sys.argv[1].rstrip("/") + "/"; OUT = sys.argv[2].rstrip("/") + "/"
D = os.path.dirname(os.path.abspath(__file__)) + "/"; R = os.path.normpath(D + "../..") + "/"
W, H, FPS = 1080, 1920, 25; TOTAL = 22.0
GOLD = (214, 178, 110); GOLD2 = (240, 214, 160); IVORY = (250, 246, 236); INK = (14, 11, 9)
ROSE = (240, 150, 170); LAV = (190, 168, 240); CHAM = (250, 220, 110)

def MS(s, st="Bold"):
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", s); f.set_variation_by_name(st); return f
def BOD(s):
    f = ImageFont.truetype(R + "assets/fonts/BodoniModa-Italic[opsz,wght].ttf", s); f.set_variation_by_name("SemiBold Italic"); return f
def COR(s, st="SemiBold Italic"):
    f = ImageFont.truetype(R + "assets/fonts/CormorantGaramond-Italic[wght].ttf", s); f.set_variation_by_name(st); return f
def cl(x): return max(0., min(1., x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x): x = cl(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

LID = Image.open(R + "assets/cutouts/anahata_lid.png").convert("RGBA")
LIT = Image.open(R + "assets/cutouts/anahata_lit.png").convert("RGBA")
FLAME = (503 / LIT.width, 170 / LIT.height)
LOGO = Image.open(R + "assets/cutouts/logo_gold.png").convert("RGBA")

def warm(c, k=(1.0, .93, .78), con=.9, blur=1.0):
    """grade the studio cutout to sit in the warm warehouse light"""
    a = np.array(c).astype(np.float32); rgb = a[..., :3]
    rgb = (rgb - 128) * con + 128; rgb *= np.array(k); a[..., :3] = np.clip(rgb, 0, 255)
    im = Image.fromarray(a.astype(np.uint8)); return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def candle_at(base, src, cx, by, h, ang=0., grade=True, shadow=True, mask=None, alpha=1.):
    """put candle with bottom-centre at (cx, by), height h; occluded by person mask (float array) if given"""
    c = src.resize((max(1, int(src.width * h / src.height)), int(h)), Image.LANCZOS)
    if grade: c = warm(c, blur=max(.4, h / 260))
    pad = Image.new("RGBA", (c.width + 2, c.height * 2 + 2)); pad.alpha_composite(c, (1, 1))  # pivot = bottom centre
    if ang: pad = pad.rotate(ang, resample=Image.BICUBIC, center=(pad.width / 2, c.height + 1))
    layer = Image.new("RGBA", (W, H))
    if shadow:
        sh = Image.new("RGBA", (W, H)); sw = c.width * .55
        sx, sy = cx, by
        ImageDraw.Draw(sh).ellipse((sx - sw, sy - h * .05, sx + sw, sy + h * .04), fill=(20, 12, 5, 120))
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(h / 25)))
    layer.alpha_composite(pad, (int(cx - pad.width / 2), int(by - c.height - 1)))
    if alpha < 1: layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    if mask is not None:
        m = Image.fromarray((np.clip((mask - .25) / .5, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), ImageChops.invert(m)))
    base.alpha_composite(layer)

def frame_of(k, i):
    n = len(os.listdir(SEG + k)); i = max(1, min(n, i))
    im = Image.open(SEG + k + "/%04d.jpg" % i).convert("RGBA")
    m = np.array(Image.open(SEG + k + "_m/%04d.png" % i)).astype(np.float32) / 255
    return im, m

TR = {k: json.load(open(SEG + k + "_track.json")) for k in "ABC"}
def tracked(k, i, anchor, h, base_ang):
    tr = TR[k][max(0, min(len(TR[k]) - 1, i - 1))]
    if len(tr) > 4:  # matrix stored
        a, b, c, d, e, f = tr[4:]; x0, y0 = anchor; x = a * x0 + b * y0 + c; y = d * x0 + e * y0 + f
    else: x, y = tr[0], tr[1]
    return x, y, h * tr[2], base_ang - tr[3]

# ---------- captions (word-by-word, current word in gold) ----------
def caption(im, words, t0, t1, t, y=1440, size=66, colors=None, lead=1.0):
    if t < t0: return
    n = len(words); span = (t1 - t0) * lead; k = min(n, int((t - t0) / span * n) + 1)
    f = MS(size, "ExtraBold"); d0 = ImageDraw.Draw(im)
    lines, cur = [], []
    for wd in words:
        test = " ".join(cur + [wd])
        if cur and d0.textlength(test, font=f) > 900: lines.append(cur); cur = [wd]
        else: cur.append(wd)
    lines.append(cur)
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); idx = 0; lh = int(size * 1.22)
    ytop = y - lh * (len(lines) - 1) / 2
    for li, ln in enumerate(lines):
        wsum = d.textlength(" ".join(ln), font=f); x = (W - wsum) / 2
        for wd in ln:
            if idx < k:
                col = IVORY
                if colors and wd.strip(",.?").lower() in colors: col = colors[wd.strip(",.?").lower()]
                elif idx == k - 1 and not colors: col = GOLD2
                age = t - (t0 + idx * span / n); sc = .82 + .18 * back(age / .18)
                fw = MS(int(size * sc), "ExtraBold")
                d.text((x + d.textlength(wd, font=f) / 2, ytop + li * lh), wd, font=fw, fill=col, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
            x += d.textlength(wd + " ", font=f); idx += 1
    sh = Image.new("RGBA", (W, H)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * .55)))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (0, 6)); im.alpha_composite(lay)

def ctext(im, y, s, f, fill, a=1.):
    lay = Image.new("RGBA", (W, H)); ImageDraw.Draw(lay).text((W / 2, y), s, font=f, fill=fill + (int(255 * a),), anchor="mm")
    im.alpha_composite(lay)

def grade_footage(im):
    a = np.array(im).astype(np.float32); a[..., 0] *= 1.03; a[..., 2] *= .94
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def punch(im, u, amt=.06):
    z = 1 + amt * (1 - ss(u / .4))
    if z <= 1.001: return im
    w, h = W / z, H / z; return im.resize((W, H), Image.LANCZOS, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))

def vignette():
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
    v = np.clip((r - .35) / .4, 0, 1) * 150; return Image.fromarray(np.dstack([np.zeros((H, W, 3)), v]).astype(np.uint8), "RGBA")
VIG = vignette()

# ---------- nose -> limbic animation ----------
def catmull(pts, n=24, closed=False):
    P = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(len(P) - 3):
        p0, p1, p2, p3 = map(np.array, P[i:i + 4])
        for s in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
    return [tuple(p) for p in out]
HEAD = catmull([(500, 1330), (470, 1200), (420, 1150), (405, 1095), (385, 1072), (392, 1046), (400, 1012), (330, 968), (382, 880),
                (388, 805), (405, 712), (470, 590), (630, 515), (790, 560), (870, 700), (872, 860), (830, 1000), (770, 1100), (765, 1330)])
BRAIN = catmull([(470, 690), (560, 610), (700, 600), (800, 680), (820, 800), (760, 900), (640, 930), (520, 900), (470, 800)], closed=True)
LIMB = catmull([(560, 880), (590, 845), (640, 840), (680, 870), (670, 905), (630, 915)], n=16)
PATH = catmull([(215, 1395), (250, 1250), (300, 1120), (350, 1010), (372, 972), (420, 905), (460, 860), (530, 860), (610, 875)], n=40)
PL = np.cumsum([0] + [math.dist(PATH[i], PATH[i + 1]) for i in range(len(PATH) - 1)])
def path_pt(s):
    s = cl(s) * PL[-1]; i = min(len(PATH) - 2, int(np.searchsorted(PL, s) - 1)); i = max(0, i)
    u = (s - PL[i]) / max(1e-6, PL[i + 1] - PL[i]); a, b = PATH[i], PATH[i + 1]; return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
S_NOSE = PL[np.argmin([math.dist(p, (372, 972)) for p in PATH])] / PL[-1]
S_BULB = PL[np.argmin([math.dist(p, (460, 860)) for p in PATH])] / PL[-1]
PRNG = np.random.default_rng(3); PARTS = [(PRNG.uniform(0, 1), PRNG.uniform(-14, 14), PRNG.uniform(3, 7), PRNG.uniform(0, 6.28)) for _ in range(90)]
ANIM_BG = None
def anim(t, u):  # u: seconds into the 5 s animation
    global ANIM_BG
    if ANIM_BG is None:
        bg = Image.new("RGBA", (W, H), INK + (255,)); g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).ellipse((250, 450, 1000, 1150), fill=(40, 70, 45, 120))
        bg.alpha_composite(g.filter(ImageFilter.GaussianBlur(160))); ANIM_BG = bg
    im = ANIM_BG.copy(); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    # head line draws on
    n = int(len(HEAD) * ss(u / .7));
    if n > 1: d.line(HEAD[:n], fill=IVORY + (235,), width=7, joint="curve")
    if u > .4:
        a = int(110 * ss((u - .4) / .5)); d.line(BRAIN + BRAIN[:1], fill=GOLD + (a,), width=4, joint="curve")
    glowL = Image.new("RGBA", (W, H))
    # candle in the corner (it is always there)
    candle_at(im, LIT, 215, 1640, 300, grade=False, shadow=False, alpha=ss(u / .4))
    fx, fy = 215, 1640 - 300 * (1 - FLAME[1])
    gd = ImageDraw.Draw(glowL); fl = 1 + .08 * math.sin(t * 23) + .05 * math.sin(t * 37)
    gd.ellipse((fx - 70 * fl, fy - 90 * fl, fx + 70 * fl, fy + 70 * fl), fill=(255, 190, 110, 90))
    # particles: frontier moves candle -> nose (0.6-2.0) -> bulb (2.0-2.9) -> limbic (2.9-3.7)
    if u < 2.0: front = S_NOSE * ss((u - .6) / 1.4)
    elif u < 2.9: front = S_NOSE + (S_BULB - S_NOSE) * ss((u - 2.0) / .9)
    else: front = S_BULB + (1 - S_BULB) * ss((u - 2.9) / .8)
    for s0, off, r, ph in PARTS:
        s = (s0 + u * .35) % 1.0 * front
        if s <= 0: continue
        x, y = path_pt(s); x += off * math.sin(u * 3 + ph); y += off * .5 * math.cos(u * 2.4 + ph)
        a = int(210 * (1 - .5 * s0)); d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD2 + (a,)); gd.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), fill=GOLD + (40,))
    # limbic glow
    if u > 3.5:
        p = ss((u - 3.5) / .5) * (1 + .12 * math.sin((u - 3.5) * 7))
        gd.ellipse((520, 790, 720, 960), fill=(ROSE[0], ROSE[1], ROSE[2], int(150 * p)))
        d.line(LIMB, fill=ROSE + (int(255 * min(1, p)),), width=9, joint="curve")
    im.alpha_composite(glowL.filter(ImageFilter.GaussianBlur(28))); im.alpha_composite(lay)
    # labels with leader lines
    def label(x, y, lx, ly, s, u0, col=GOLD2, anc=None):
        a = ss((u - u0) / .3)
        if a <= 0: return
        L = Image.new("RGBA", (W, H)); dl = ImageDraw.Draw(L)
        ey = ly + (30 if ly < y else -30) if anc else ly
        dl.line([(x, y), (lx, ey)], fill=col + (int(200 * a),), width=3); dl.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (int(255 * a),))
        if anc: dl.text((lx, ly), s, font=MS(36, "Bold"), fill=col + (int(255 * a),), anchor=anc)
        else: dl.text((lx + (12 if lx > x else -12), ly), s, font=MS(36, "Bold"), fill=col + (int(255 * a),), anchor="lm" if lx > x else "rm")
        im.alpha_composite(L)
    label(352, 985, 160, 900, "NOSE", 1.4)
    label(460, 860, 470, 420, "OLFACTORY BULB", 2.4, anc="mm")
    label(640, 875, 780, 1200, "LIMBIC SYSTEM", 3.6, ROSE, anc="mm")
    return im

# ---------- end card ----------
def endcard(t, u):
    im = Image.new("RGBA", (W, H), INK + (255,))
    g = Image.new("RGBA", (W, H)); fl = 1 + .06 * math.sin(t * 19) + .04 * math.sin(t * 31)
    ImageDraw.Draw(g).ellipse((540 - 330 * fl, 700 - 330 * fl, 540 + 330 * fl, 700 + 330 * fl), fill=(120, 80, 40, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(150)))
    h = 820 + 40 * ss(u / 4.5); by = 1320
    candle_at(im, LIT, 540, by, h, grade=False, shadow=False)
    fx = 540 - h * LIT.width / LIT.height / 2 + h * LIT.width / LIT.height * FLAME[0]; fy = by - h + h * FLAME[1]
    gl = Image.new("RGBA", (W, H)); ImageDraw.Draw(gl).ellipse((fx - 60 * fl, fy - 80 * fl, fx + 60 * fl, fy + 50 * fl), fill=(255, 200, 120, 110))
    im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(30)))
    lw = 230; l = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width)), Image.LANCZOS)
    a = ss(u / .5); l.putalpha(l.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(l, ((W - lw) // 2, 150))
    f = BOD(72); words = ["Rose", "·", "Lavender", "·", "Chamomile"]; cols = [ROSE, GOLD, LAV, GOLD, CHAM]
    d0 = ImageDraw.Draw(im); tw = sum(d0.textlength(w_ + " ", font=f) for w_ in words); x = (W - tw) / 2
    for i, (w_, c) in enumerate(zip(words, cols)):
        aa = ss((u - .3 - i * .18) / .3)
        if aa > 0:
            L = Image.new("RGBA", (W, H)); ImageDraw.Draw(L).text((x, 1450), w_, font=f, fill=c + (int(255 * aa),), anchor="lm"); im.alpha_composite(L)
        x += d0.textlength(w_ + " ", font=f)
    ctext(im, 1545, "all in one candle.", COR(64), IVORY, ss((u - 1.3) / .4))
    ctext(im, 1700, "ANAHATA HEART CHAKRA CANDLE", MS(34, "SemiBold"), GOLD, ss((u - 1.8) / .4))
    ctext(im, 1760, "miamorparis.in", MS(34, "Medium"), IVORY, ss((u - 2.1) / .4))
    if u > 4.0: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ss((u - 4.1) / .4)))))
    return im

# ---------- timeline ----------
FLOWERS = {"rose,": ROSE, "rose": ROSE, "lavender": LAV, "chamomile": CHAM}
def frame(t):
    if t < 2.5:  # A slowed to 0.8x, small candle on the right shelf
        u = t; i = 1 + int(u * FPS * .8); im, m = frame_of("A", i); im = grade_footage(im)
        x, y, h, ang = tracked("A", i, (880, 440), 112, 0); candle_at(im, LID, x, y, h, ang, mask=m)
        im = punch(im, u); im.alpha_composite(VIG)
        caption(im, "Feel like your heart chakra is getting weak?".split(), .1, 2.35, t)
    elif t < 5.5:
        u = t - 2.5; i = 1 + int(u * FPS); im, m = frame_of("B", i); im = grade_footage(im)
        x, y, h, ang = tracked("B", i, (932, 560), 165, -12); candle_at(im, LID, x, y, h, ang, mask=m)
        im = punch(im, u); im.alpha_composite(VIG)
        caption(im, "Mix rose, lavender and chamomile".split(), 2.6, 4.9, t, colors=FLOWERS)
    elif t < 7.5:
        u = t - 5.5; i = 1 + int(u * FPS); im, m = frame_of("C", i); im = grade_footage(im)
        x, y, h, ang = tracked("C", i, (892, 812), 215, -24); candle_at(im, LID, x, y, h, ang, mask=m)
        im = punch(im, u); im.alpha_composite(VIG)
        caption(im, "and burn them. That's aromatherapy.".split(), 5.55, 7.2, t)
    elif t < 12.5:
        u = t - 7.5; im = anim(t, u)
        if u < 2.6: caption(im, "Scent travels from your nose straight to the limbic system".split(), 7.6, 10.0, t, y=1790, size=50)
        else: caption(im, "the part of your brain linked to emotion and memory".split(), 10.1, 12.2, t, y=1790, size=50)
        if u < .2: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - u / .2)))))
    elif t < 14.5:  # office: candle peeks in from the right edge, behind him
        u = t - 12.5; i = 1 + int(u * FPS); im, m = frame_of("E", i); im = grade_footage(im)
        cx = 1080 + 230 - 300 * ss((u - .25) / .55) + 8 * math.sin(u * 5); candle_at(im, LID, cx, 1010, 430, 0, mask=m)
        im = punch(im, u); im.alpha_composite(VIG)
        caption(im, "That's why so many people find these scents calming.".split(), 12.55, 14.3, t)
    elif t < 17.5:
        u = t - 14.5
        if u < 1.5:
            i = 1 + int(u * FPS); im, m = frame_of("F", i); im = grade_footage(im)
            by = 2150 - 880 * back((u - .15) / .6); candle_at(im, LID, 860, by, 560, -4, mask=m)
            im = punch(im, u)
        else:  # freeze, blur, candle comes to the front
            v = u - 1.5; im, m = frame_of("F", 38); im = grade_footage(im)
            im = im.filter(ImageFilter.GaussianBlur(14 * ss(v / .4))); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(120 * ss(v / .4)))))
            p = back(v / .5); cx = 860 + (540 - 860) * p; by = 1270 + (1330 - 1270) * p; h = 560 + (900 - 560) * p
            candle_at(im, LID, cx, by, h, -4 * (1 - cl(p)), shadow=False, grade=v < .3)
        im.alpha_composite(VIG)
        if u < 1.5: caption(im, "And that's exactly why we made the".split(), 14.55, 15.9, t)
        else:
            v = u - 1.5; ctext(im, 1520, "Anahata", BOD(96), GOLD2, ss((v - .3) / .3)); ctext(im, 1630, "Heart Chakra Candle", BOD(84), IVORY, ss((v - .5) / .3))
            if v < .14: im.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 200, int(140 * (1 - v / .14)))))
    else:
        u = t - 17.5; im = endcard(t, u)
        if u < .15: im.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 200, int(160 * (1 - u / .15)))))
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 3:  # preview stills
        for s in sys.argv[3].split(","): frame(float(s)).save(OUT + "st_%05.2f.jpg" % float(s), quality=88)
        sys.exit()
    n = int(TOTAL * FPS); tmp = OUT + "v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + "music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", OUT + "chakra_candle_reel.mp4"], check=True)
    print("done")
