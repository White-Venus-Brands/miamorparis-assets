"""Full 'Santa's busy, we deliver in 2 hours' Reel (5 Dec): half 1 (build_santa_v2.py frames) + half 2 from IMG_5534
(the team packing a Hold Mi gift: bubble wrap, box, Mi Amor tape) sped up on the beat + black end page, one song throughout.
Usage: python3 build_santa_full.py HALF1_FRAMES_DIR HALF2_SRC_FRAMES_DIR WORKDIR"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
H1, H2, WORK = [a.rstrip("/") + "/" for a in sys.argv[1:4]]; os.makedirs(WORK, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)) + "/"; R = os.path.normpath(D + "../..") + "/"
sys.path.insert(0, R + "posts/2026-11-27-jingle-shorts"); _a = sys.argv; sys.argv = [_a[0], WORK, "santa"]
import build_jingle as J
sys.argv = _a
W, H, FPS, SR, P = J.W, J.H, J.FPS, J.SR, J.P
h1 = sorted(f for f in os.listdir(H1) if f.endswith(".jpg")); h2 = sorted(os.listdir(H2))
T1 = len(h1) / FPS
# (source from, source to, beats): pick up -> bubble wrap -> into the box -> flaps -> Mi Amor tape -> finished box
SEGS = [(1.0, 3.0, 2), (3.0, 9.0, 4), (13.0, 16.5, 3), (16.5, 20.0, 2), (20.0, 30.0, 4), (31.0, 35.0, 4)]
T2 = sum(b for *_, b in SEGS) * P; E0 = T1 + T2; TOTAL = round((E0 + 3.6) * FPS) / FPS
LOGO = Image.open(R + "assets/cutouts/logo_gold.png").convert("RGBA")
def look(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; a = .03 + a * .97; a = a ** np.array([.92, .95, 1.0])
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).convert("RGBA")
def small(im, txt):
    d = ImageDraw.Draw(im); f = J.MS(34); d.text((48, H - 120), txt, font=f, fill=(255, 255, 255, 235), stroke_width=3, stroke_fill=(0, 0, 0, 180))
def endcard(t):
    u = t - E0; im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); im.alpha_composite(J.snow(t))
    lg = LOGO.resize((300, int(300 * LOGO.height / LOGO.width)), Image.LANCZOS); y0 = 560
    a = J.ss(u / .35); lg2 = lg.copy(); lg2.putalpha(lg.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(lg2, ((W - lg.width) // 2, int(y0 - 30 * (1 - a))))
    y = y0 + lg.height + 70
    def pop(dl, yy, txt, f, c, st=None):
        if u >= dl: J.popt(im, yy, txt, u - dl, f, c) if st is None else J.popt(im, yy, txt, u - dl, f, c, st)
    pop(.3, y, "CHRISTMAS DEALS", J.MS(88), J.GOLD); pop(.45, y + 105, "ARE ON", J.MS(88), J.GOLD)
    d = ImageDraw.Draw(im); ln = J.ss((u - .7) / .3)
    if ln > 0: d.line((W / 2 - 220 * ln, y + 250, W / 2 + 220 * ln, y + 250), fill=J.GOLD + (255,), width=3)
    pop(.8, y + 300, "Visit us", J.BOD(70), J.IVORY, 0)
    pop(1.0, y + 400, "O-17, Lajpat Nagar-II, New Delhi", J.MS(46), J.IVORY); pop(1.15, y + 470, "R Cube Monad Mall, Noida", J.MS(46), J.IVORY)
    pop(1.4, y + 590, "miamorparis.in", J.BOD(66), J.GOLD2, 0)
    return im

def frame(i):
    t = i / FPS
    if t < T1: return Image.open(H1 + h1[i]).convert("RGB")
    if t >= E0:
        im = endcard(t)
        if t - E0 < .12: J.flash(im, t - E0, a=120, d=.12)
        if t > TOTAL - .4: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * J.ss((t - TOTAL + .4) / .4)))))
        return im.convert("RGB")
    u = t - T1; c = 0
    for k, (s0, s1, b) in enumerate(SEGS):
        d = b * P
        if u < c + d or k == len(SEGS) - 1: break
        c += d
    v = (u - c) / d; src = s0 + (s1 - s0) * min(v, 1)
    im = look(Image.open(H2 + h2[min(int(src * 25), len(h2) - 1)]))
    if u - c < .1: J.flash(im, u - c, a=60, d=.1)
    if u < 2.4: J.popt(im, 300, "BUT WE'RE HERE.", u - .05, J.MS(92), J.IVORY)
    else:
        J.popt(im, 300, "YOUR GIFT SETS", u - 2.4, J.MS(92), J.IVORY); J.popt(im, 410, "IN 2 HOURS*", u - 2.6, J.MS(120), J.GOLD)
    small(im, "*Order within business hours")
    return im.convert("RGB")

if __name__ == "__main__":
    if os.environ.get("ONLY"):
        for s_ in os.environ["ONLY"].split(","): frame(int(float(s_) * FPS)).save(WORK + f"f_{s_}.jpg", quality=85)
        print("T1", T1, "T2", round(T2, 2), "TOTAL", TOTAL); sys.exit()
    fd = WORK + "fr/"; os.makedirs(fd, exist_ok=True)
    for i in range(int(round(TOTAL * FPS))): frame(i).save(fd + f"{i:04d}.jpg", quality=93)
    n = int(round(TOTAL * SR)); a = J.SNG[:n].copy(); fo = int(.6 * SR); a[-fo:] *= np.linspace(1, 0, fo)[:, None]; a *= 10 ** (-1 / 20) / np.max(np.abs(a))
    with wave.open(fd + "a.wav", "wb") as w_: w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", fd + "%04d.jpg", "-i", fd + "a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", D + "santa_2hr_reel.mp4"], check=True)
    print("done", TOTAL)
