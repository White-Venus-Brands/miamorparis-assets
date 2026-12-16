# Valentine's teaser: kinetic type + real product motion graphics (new style, not stick figures)
import sys, math, random, subprocess
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from story_lib import BOD, BODR, MON, ss, lerp, eob

W, H, FPS = 1080, 1920, 25
B = 60 / 90; T = 24 * B; NF = int(T * FPS)
CUT = "/home/claude/miamorparis-assets/assets/cutouts/"
OUT = "/home/claude/miamorparis-assets/posts/2026-12-16-valentine-motion/"
GOLD = (212, 175, 105); IVORY = (246, 238, 226); BLUSH = (232, 150, 160); RED = (196, 40, 62)

# background: deep wine radial glow
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
g = np.clip(1 - d * 1.6, 0, 1)[..., None]
BG = (np.array([18, 6, 10]) * (1 - g) + np.array([92, 18, 36]) * g).astype(np.uint8)

def load(n, h):
    im = Image.open(CUT + n).convert("RGBA"); r = h / im.height
    return im.resize((int(im.width * r), int(h)), Image.LANCZOS)
LIITA = load("liita.png", 820); MR = load("mraqua_perf.png", 700); MISS = load("missaqua_perf.png", 700); LOGO = load("logo_gold.png", 130)

def heart_pts(cx, cy, s, n=120, upto=1.0):
    pts = []
    for i in range(int(n * upto) + 1):
        t = math.pi * 2 * i / n - math.pi
        x = 16 * math.sin(t) ** 3; y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s, cy + y * s))
    return pts

rng = random.Random(7)
DUST = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.3, 1), rng.uniform(0, 6.28)) for _ in range(140)]
HEARTS = [(rng.uniform(80, W - 80), rng.uniform(0, 1), rng.uniform(0.6, 1.6), rng.uniform(0, 6.28)) for _ in range(26)]

def glow_layer(draw_fn, blur=18):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(L)); G = L.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(G, L)

def ctext(d, y, s, font, col, a=255, x=W / 2):
    d.text((x, y), s, font=font, fill=col + (int(a),), anchor="mm")

def frame(i):
    t = i / FPS; b = t / B
    im = Image.fromarray(BG).convert("RGBA")
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for (x, y, z, ph) in DUST:  # drifting gold dust
        yy_ = (y - t * 30 * z) % H; a = int(120 * z * (0.6 + 0.4 * math.sin(t * 2 + ph)))
        d.ellipse([x - 2 * z, yy_ - 2 * z, x + 2 * z, yy_ + 2 * z], fill=GOLD + (a,))
    im = Image.alpha_composite(im, L)

    if b < 4:  # S1: one gold line draws a heart
        u = ss(b / 3)
        def dr(dd):
            pts = heart_pts(W / 2, 880, 24, upto=u)
            if len(pts) > 1: dd.line(pts, fill=GOLD + (255,), width=9, joint="curve")
        im = Image.alpha_composite(im, glow_layer(dr))
        d = ImageDraw.Draw(im)
        ctext(d, 1430, "14 . 02", BODR(110), IVORY, 255 * ss((b - 2) / 1))
    elif b < 10:  # S2: kinetic words on the beat
        words = [("Some", 0), ("scents", 1), ("feel like", 2), ("falling", 3), ("in love.", 4)]
        d = ImageDraw.Draw(im); bb = b - 4
        for k, (w_, at) in enumerate(words):
            if bb < at: continue
            p = ss((bb - at) / 0.35); sc = lerp(1.35, 1.0, eob((bb - at) / 0.5))
            col = BLUSH if w_ == "falling" else IVORY
            f = BOD(int(150 * sc)) if k >= 3 else BOD(int(120 * sc))
            ctext(d, 640 + k * 190 + (1 - p) * 40, w_, f, col, 255 * p)
        if bb > 4.4:
            hp = eob((bb - 4.4) / 0.6)
            dd = ImageDraw.Draw(im); dd.polygon(heart_pts(W / 2, 1640, 3.2 * hp + 0.1), fill=RED + (255,))
    elif b < 15:  # S3: Love Is In The Air rises through floating hearts
        bb = b - 10; u = eob(bb / 1.6)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for (x, y0, s, ph) in HEARTS:
            q = (y0 + bb * 0.18 * s) % 1; y = H * (1.05 - q * 1.1)
            d.polygon(heart_pts(x + 30 * math.sin(bb * 1.5 + ph), y, 1.4 * s), fill=BLUSH + (int(170 * math.sin(q * math.pi)),))
        im = Image.alpha_composite(im, L)
        halo = glow_layer(lambda dd: dd.ellipse([W / 2 - 300, 760, W / 2 + 300, 1360], fill=GOLD + (int(70 * u),)), 80)
        im = Image.alpha_composite(im, halo)
        y = int(lerp(H + 50, 1450, u)) - LIITA.height
        im.alpha_composite(LIITA, (W // 2 - LIITA.width // 2, y))
        d = ImageDraw.Draw(im)
        ctext(d, 360, "Love Is", BOD(130), IVORY, 255 * ss((bb - 1.2) / 0.6))
        ctext(d, 500, "In The Air", BOD(130), BLUSH, 255 * ss((bb - 2.0) / 0.6))
    elif b < 20:  # S4: Mr & Miss Aqua meet in the middle
        bb = b - 15; u = ss(bb / 1.6)
        im.alpha_composite(MR, (int(lerp(-MR.width, W / 2 - MR.width - 30, u)), 1500 - MR.height))
        im.alpha_composite(MISS, (int(lerp(W, W / 2 + 30, u)), 1500 - MISS.height))
        if bb > 1.6:
            hp = eob((bb - 1.6) / 0.5)
            im = Image.alpha_composite(im, glow_layer(lambda dd: dd.polygon(heart_pts(W / 2, 640, 5 * hp + 0.1), fill=RED + (255,)), 22))
        d = ImageDraw.Draw(im)
        for k, w_ in enumerate(["His.", "Hers.", "Yours."]):
            at = 2 + k
            if bb >= at: ctext(d, 1650, "", BOD(10), IVORY)
        line = " ".join(w_ for k, w_ in enumerate(["His.", "Hers.", "Yours."]) if bb >= 2 + k)
        if line: ctext(d, 1660, line, BOD(110), IVORY)
    else:  # S5: end card
        bb = b - 20; d = ImageDraw.Draw(im)
        im.alpha_composite(LOGO, (W // 2 - LOGO.width // 2, 560))
        ctext(d, 820, "Valentine's Day", BOD(120), IVORY, 255 * ss(bb / 0.6))
        ctext(d, 940, "14 February", MON(44, "SemiBold"), GOLD, 255 * ss((bb - 0.4) / 0.6))
        dd = ImageDraw.Draw(im); dd.line([(W / 2 - 80, 1030), (W / 2 + 80, 1030)], fill=GOLD + (int(255 * ss((bb - 0.8) / 0.5)),), width=3)
        ctext(d, 1120, "Find the one that feels like love", BOD(56), BLUSH, 255 * ss((bb - 1.0) / 0.6))
        ctext(d, 1220, "Comment SCENT for the quiz", MON(46, "SemiBold"), IVORY, 255 * ss((bb - 1.6) / 0.6))
        ctext(d, 1700, "miamorparis.in", MON(34), GOLD, 255 * ss((bb - 2.0) / 0.6))
    # vignette fade in/out
    a = np.asarray(im.convert("RGB")).copy()
    k = min(1, t / 0.4, (T - t) / 0.5)
    if k < 1: a = (a * max(0, k)).astype(np.uint8)
    return a

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for s in sys.argv[1:]:
            Image.fromarray(frame(int(float(s) * FPS))).save(f"/tmp/vd_{s}.jpg", quality=85)
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-ss", "9.497", "-t", f"{T:.3f}", "-i", "/home/claude/miamorparis-assets/assets/music/zephira-lofi-reel.mp3",
                              "-filter_complex", f"[1:a]volume=0.9,afade=t=in:st=0:d=0.3,afade=t=out:st={T-1.2:.2f}:d=1.2[a]",
                              "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT + "valentine_teaser.mp4"], stdin=subprocess.PIPE)
        for i in range(NF): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait(); print("done", T)
