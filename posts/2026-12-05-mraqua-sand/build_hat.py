"""Mr Aqua sand reveal (Canva AI video, 5 Dec) + the twist Tannay asked for: once the bottle is out, the frame holds,
a real Santa hat (cut from his Love Is In The Air Christmas photo) drops onto the cap, and Punjabi Jingle Bell kicks in.
Calm part: a soft synthesized surf + pad bed (the Canva download has no audio).
Usage: python3 build_hat.py WORKDIR SRC.mp4 [TEST]"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
WORK = sys.argv[1].rstrip("/") + "/"; SRC = sys.argv[2]; TEST = len(sys.argv) > 3; os.makedirs(WORK, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)) + "/"; R = os.path.normpath(D + "../..") + "/"
sys.path.insert(0, R + "posts/2026-11-27-jingle-shorts"); _a = sys.argv; sys.argv = [_a[0], WORK, "santa"]
import build_jingle as J
sys.argv = _a
W, H, FPS, SR = 1080, 1920, 25, J.SR
fd = WORK + "src/"
if not os.path.isdir(fd) or not os.listdir(fd):
    os.makedirs(fd, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", "-q:v", "2", fd + "%04d.jpg"], check=True)
FR = sorted(os.listdir(fd)); NV = len(FR); TV = NV / FPS
HOLD0 = TV; LAND = TV + .55; END0 = LAND + 2.4; TOTAL = round((END0 + 3.6) * FPS) / FPS
HAT = Image.open(R + "assets/cutouts/santa_hat_real.png").convert("RGBA")
CAP = (540, 352, 362)          # cap top centre x, y and cap width on the final frame (1080x1920)
S = 1.7; HW, HH = int(HAT.width * S), int(HAT.height * S); HATS = HAT.resize((HW, HH), Image.LANCZOS)
ANCH = (300 * S, 78 * S)       # point on the hat (band bottom, centre) that sits on the cap

LOGO = Image.open(R + "assets/cutouts/logo_gold.png").convert("RGBA")
def endcard(t):
    """black page: logo, name, Christmas deals, both stores (song keeps playing)"""
    u = t - END0; im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); im.alpha_composite(J.snow(t))
    lg = LOGO.resize((300, int(300 * LOGO.height / LOGO.width)), Image.LANCZOS); y0 = 560
    a = J.ss(u / .35); lg2 = lg.copy(); lg2.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lg2, ((W - lg.width) // 2, int(y0 - 30 * (1 - a))))
    y = y0 + lg.height + 70
    def pop(dl, yy, txt, f, c, st=None):
        if u >= dl: J.popt(im, yy, txt, u - dl, f, c) if st is None else J.popt(im, yy, txt, u - dl, f, c, st)
    pop(.3, y, "CHRISTMAS DEALS", J.MS(88), J.GOLD); pop(.45, y + 105, "ARE ON", J.MS(88), J.GOLD)
    d = ImageDraw.Draw(im); ln = J.ss((u - .7) / .3)
    if ln > 0: d.line((W / 2 - 220 * ln, y + 250, W / 2 + 220 * ln, y + 250), fill=J.GOLD + (255,), width=3)
    pop(.8, y + 300, "Visit us", J.BOD(70), J.IVORY, 0)
    pop(1.0, y + 400, "O-17, Lajpat Nagar-II, New Delhi", J.MS(46), J.IVORY)
    pop(1.15, y + 470, "R Cube Monad Mall, Noida", J.MS(46), J.IVORY)
    pop(1.4, y + 590, "miamorparis.in", J.BOD(66), J.GOLD2, 0)
    return im

def frame(t):
    if t >= END0:
        im = endcard(t)
        if t - END0 < .12: J.flash(im, t - END0, a=120, d=.12)
        if t > TOTAL - .4: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * J.ss((t - TOTAL + .4) / .4)))))
        return im.convert("RGB")
    i = min(int(t * FPS), NV - 1); im = Image.open(fd + FR[i]).convert("RGBA")
    if t < 1.8: J.popt(im, 260, "wait for it...", t - .15, J.BOD(76), J.GOLD2, 0)
    if t >= LAND - .4:
        u = t - (LAND - .4)
        if u < .4: dy = -1300 * (1 - (u / .4) ** 2); rot = 6 * (1 - u / .4)
        else:
            v = u - .4; dy = -38 * math.exp(-v * 9) * abs(math.sin(v * 18)); rot = -3 * math.exp(-v * 7) * math.sin(v * 16)
        h = HATS.rotate(rot, resample=Image.BICUBIC, center=ANCH)
        if u >= .4:  # contact shadow on the cap
            sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).ellipse((CAP[0] - CAP[2] * .55, CAP[1] - 10, CAP[0] + CAP[2] * .55, CAP[1] + 26), fill=(0, 0, 0, 90))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        im.alpha_composite(h, (int(CAP[0] - ANCH[0]), int(CAP[1] - ANCH[1] + dy)))
    if t >= LAND:
        im.alpha_composite(J.snow(t)); J.flash(im, t - LAND, a=150)
        if t - LAND < .35: im = J.punch(im, t - LAND)
    if t > TOTAL - .4: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * J.ss((t - TOTAL + .4) / .4)))))
    return im.convert("RGB")

def bed(n):
    """soft surf: band-limited noise in slow swells, plus a warm pad (A major add9)"""
    rng = np.random.default_rng(3); x = np.arange(n) / SR
    nz = rng.standard_normal(n).astype(np.float32); y = np.zeros(n, np.float32); a = 0.
    k = 1 - math.exp(-2 * math.pi * 900 / SR)
    for i in range(n): a += k * (nz[i] - a); y[i] = a
    surf = y * (.35 + .65 * np.clip(np.sin(2 * np.pi * x / 4.2 - 1.2), 0, 1) ** 2)
    pad = sum(np.sin(2 * np.pi * f * x + p) * g for f, g, p in [(110, .5, 0), (164.8, .35, 1), (220, .3, 2), (277.2, .22, .5), (329.6, .18, 1.5), (493.9, .08, 2.5)])
    pad *= .5 + .5 * np.sin(2 * np.pi * x / 6.0) ** 2
    return surf / (np.abs(surf).max() + 1e-9) * .6 + pad / (np.abs(pad).max() + 1e-9) * .35
def whoosh():
    L = int(.4 * SR); rng = np.random.default_rng(8); n_ = rng.standard_normal(L); y = np.zeros(L); a = 0.
    for i in range(L): c = .02 + .3 * (i / L) ** 2; a = c * n_[i] + (1 - c) * a; y[i] = a
    return y * np.linspace(0, 1, L) ** 2
def build_audio(path):
    n = int(round(TOTAL * SR)); L = int(LAND * SR)
    b = bed(L); b *= np.linspace(1, .2, L) ** .3 if False else 1; fo = int(.05 * SR); b[-fo:] *= np.linspace(1, 0, fo)
    song = J.SNG[int((J.DR[0] - .03) * SR):].copy()[:n - L + int(.03 * SR)]
    rs = np.sqrt(np.mean(song ** 2)); b *= rs / np.sqrt(np.mean(b ** 2)) * 10 ** (-9 / 20)        # calm part sits well under the drop
    mix = np.zeros((n, 2), np.float32); mix[:L] += b[:, None]
    s0 = L - int(.03 * SR); m = min(len(song), n - s0); mix[s0:s0 + m] += song[:m]
    wh = whoosh(); wh = wh / np.abs(wh).max() * rs * 1.5; i = int((LAND - .4) * SR); mix[i:i + len(wh)] += wh[:n - i][:, None]
    fo = int(.4 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]; mix *= 10 ** (-1 / 20) / np.max(np.abs(mix))
    with wave.open(path, "wb") as w_: w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((mix * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if TEST:
        for t in [LAND + 1.5, END0 + .2, END0 + 2.5]: frame(t).save(WORK + f"t_{t:.2f}.jpg", quality=85)
        print("TV", TV, "LAND", LAND, "TOTAL", TOTAL); sys.exit()
    of = WORK + "out/"; os.makedirs(of, exist_ok=True)
    for i in range(int(round(TOTAL * FPS))): frame(i / FPS).save(of + f"{i:04d}.jpg", quality=93)
    build_audio(of + "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", of + "%04d.jpg", "-i", of + "a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18",
                    "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", D + "mraqua_sand_santa.mp4"], check=True)
    print("done", TOTAL)
