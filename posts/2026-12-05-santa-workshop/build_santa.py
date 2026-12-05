"""'Santa's busy, we deliver in 2 hours' Reel (5 Dec). Half 1: Tannay as Santa with the list in the warehouse (IMG_5513),
cut on the beat of Punjabi Jingle Bell (intro under the list, drop on the first pick). Half 2: the packing team (to come).
Usage: python3 build_santa.py WORKDIR [half1]"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image
WORK = sys.argv[1].rstrip("/") + "/"; os.makedirs(WORK, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)) + "/"; R = os.path.normpath(D + "../..") + "/"
sys.path.insert(0, R + "posts/2026-11-27-jingle-shorts"); _a = sys.argv; sys.argv = [_a[0], WORK, "santa"]
import build_jingle as J
sys.argv = _a
W, H, FPS, SR, P = J.W, J.H, J.FPS, J.SR, J.P
SRC = "/mnt/user-data/uploads/IMG_5513.mov"
CLEAN = os.environ.get("CLEAN") == "1"   # no text, no flashes: for the AI background edit
# (source start s, beats): list -> scanning shelves -> picks (drop lands on the first counter pick)
HALF1 = [(0.8, 3), (6.5, 2), (14.6, 2), (17.6, 2), (30.6, 2), (22.6, 2), (40.6, 2), (43.6, 2), (46.6, 2), (53.6, 3)]
TEXT1 = [(0.2, 1.9, "SANTA'S LIST THIS YEAR:"), (1.0, 1.9, "too long."), (None, None, None)]

def seg_frames(start, n, tag):
    fd = WORK + f"s_{tag}/"
    if not os.path.isdir(fd) or len(os.listdir(fd)) < n:
        os.makedirs(fd, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-i", SRC, "-frames:v", str(n), "-vf",
                        f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-q:v", "2", fd + "%04d.jpg"], check=True)
    return fd, sorted(os.listdir(fd))
def grade(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; a = .02 + a * .97; a = a ** np.array([.95, 1., 1.06])
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).convert("RGBA")

def half1():
    cuts = []; t = 0.
    for k, (s, b) in enumerate(HALF1):
        d = b * P; n = int(round((t + d) * FPS)) - int(round(t * FPS)); cuts.append((t, s, n, k)); t += d
    total = t; out = []
    for t0, s, n, k in cuts:
        fd, fs = seg_frames(s, n + 2, k)
        for i in range(n):
            tt = t0 + i / FPS; im = grade(Image.open(fd + fs[min(i, len(fs) - 1)]))
            if i < 3 and k and not CLEAN: J.flash(im, i / FPS, a=70, d=.1)
            if CLEAN: pass
            elif tt < 1.9: J.popt(im, 300, "SANTA'S LIST THIS YEAR:", tt - .1, J.MS(72))
            if not CLEAN and 1.0 <= tt < 4.4: J.popt(im, 400, "too long.", tt - 1.0, J.BOD(96), J.GOLD2, 0)
            if not CLEAN and tt >= J.DR[0]: J.popt(im, 300, "SANTA'S BUSY.", tt - J.DR[0], J.MS(96), J.GOLD)
            out.append(im.convert("RGB"))
    return out, total

if __name__ == "__main__":
    frames, total = half1(); fd = WORK + ("fr_h1c/" if CLEAN else "fr_h1/"); os.makedirs(fd, exist_ok=True)
    for i, im in enumerate(frames): im.save(fd + f"{i:04d}.jpg", quality=93)
    n = len(frames); a = J.SNG[:int(n / FPS * SR)].copy(); fo = int(.3 * SR); a[-fo:] *= np.linspace(1, 0, fo)[:, None]; a *= 10 ** (-1 / 20) / np.max(np.abs(a))
    with wave.open(fd + "a.wav", "wb") as w_: w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", fd + "%04d.jpg", "-i", fd + "a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", D + ("santa_half1_clean.mp4" if CLEAN else "santa_half1_preview.mp4")], check=True)
    print("done", round(n / FPS, 2))
