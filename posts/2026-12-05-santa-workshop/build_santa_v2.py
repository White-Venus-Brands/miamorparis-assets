"""Santa half 1, v2 (5 Dec): Tannay liked the AI-cleaned, Christmas-decorated stockroom but the AI changed the products.
So: shelf shots from the AI edit (no Mi Amor products in them, only plain shipping boxes), then the counter shots from
his ORIGINAL 4K footage as tight close-ups on his hands and the real gift sets (the cluttered wall stays out of frame).
Usage: python3 build_santa_v2.py WORKDIR EDIT_FRAMES_DIR"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image
WORK = sys.argv[1].rstrip("/") + "/"; FE = sys.argv[2].rstrip("/") + "/"; os.makedirs(WORK, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)) + "/"; R = os.path.normpath(D + "../..") + "/"
sys.path.insert(0, R + "posts/2026-11-27-jingle-shorts"); _a = sys.argv; sys.argv = [_a[0], WORK, "santa"]
import build_jingle as J
sys.argv = _a
W, H, FPS, SR, P = J.W, J.H, J.FPS, J.SR, J.P
SRC = "/mnt/user-data/uploads/IMG_5513.mov"
SHELF_END = J.DR[0]                               # AI-edit shelf shots until the drop, then the real products on the drop
EDIT_KEEP = [(0.0, 2.58), (3.58, 5.75)]           # edit shots with no products (2.58-3.58 has AI-made products: dropped)
CLOSE = [(40.6, 2), (43.6, 2), (46.6, 2), (50.0, 2), (53.6, 3)]  # counter close-ups: source second, beats
CROP = "crop=1060:1884:1100:1450"                 # hands + gift sets, in the 2160x3840 portrait frame
fe = sorted(os.listdir(FE))

def close_frames(start, n, k):
    fd = WORK + f"c_{k}/"
    if not os.path.isdir(fd) or len(os.listdir(fd)) < n:
        os.makedirs(fd, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-i", SRC, "-frames:v", str(n), "-vf", f"fps={FPS},{CROP},scale={W}:{H}:flags=lanczos", "-q:v", "2", fd + "%04d.jpg"], check=True)
    return fd, sorted(os.listdir(fd))
def look(im):   # match the bright, clean edit: lift, a touch warm
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; a = .03 + a * .97; a = a ** np.array([.9, .93, .98])
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).convert("RGBA")

def text(im, t):
    if t < 1.9: J.popt(im, 300, "SANTA'S LIST THIS YEAR:", t - .1, J.MS(72))
    if 1.0 <= t < 4.4: J.popt(im, 400, "too long.", t - 1.0, J.BOD(96), J.GOLD2)
    if t >= J.DR[0]: J.popt(im, 300, "SANTA'S BUSY.", t - J.DR[0], J.MS(96), J.GOLD)

frames = []; n_shelf = int(round(SHELF_END * FPS))
for i in range(n_shelf):
    t = i / FPS; te = t if t < EDIT_KEEP[0][1] else EDIT_KEEP[1][0] + (t - EDIT_KEEP[0][1])
    im = Image.open(FE + fe[min(int(te * 24), len(fe) - 1)]).convert("RGBA")
    if abs(t - EDIT_KEEP[0][1]) < .05: J.flash(im, 0, a=60, d=.1)
    text(im, t); frames.append(im.convert("RGB"))
t0 = SHELF_END
for k, (s, b) in enumerate(CLOSE):
    n = int(round((t0 + b * P) * FPS)) - int(round(t0 * FPS)); fd, fs = close_frames(s, n + 2, k)
    for i in range(n):
        t = t0 + i / FPS; im = look(Image.open(fd + fs[min(i, len(fs) - 1)]))
        if i < 3: J.flash(im, i / FPS, a=70, d=.1)
        text(im, t); frames.append(im.convert("RGB"))
    t0 += b * P
fd = WORK + "fr_v2/"; os.makedirs(fd, exist_ok=True)
for i, im in enumerate(frames): im.save(fd + f"{i:04d}.jpg", quality=93)
n = len(frames); a = J.SNG[:int(n / FPS * SR)].copy(); fo = int(.3 * SR); a[-fo:] *= np.linspace(1, 0, fo)[:, None]; a *= 10 ** (-1 / 20) / np.max(np.abs(a))
with wave.open(fd + "a.wav", "wb") as w_: w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((a * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", fd + "%04d.jpg", "-i", fd + "a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18",
                "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", D + "santa_half1_v2.mp4"], check=True)
print("done", round(n / FPS, 2))
