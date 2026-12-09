# Cut real-hand BTS clips into the hand-drawn bouncy-castle reel (narration stays on top).
import os, sys, subprocess
ARGS = sys.argv[1:]
os.environ["SKETCH"] = "1"; sys.argv = ["x", "0"]
import numpy as np, cv2
from PIL import Image
import vo_bounce as V, story_lib as L, sketch
HD = "/home/claude/work/hands/"
FPS = 25
# (video window a,b) <- (clip, clip range c0,c1, keyframe used for colour match)
WIN = [(0.0, 2.4, "c2.mp4", 0.0, 5.08, "keys/A_start.png"),
       (36.9, 39.45, "c3.mp4", 0.0, 5.08, "keys/B_start.png"),
       (59.61, 60.81, "c1.mp4", 0.8, 5.0, "keys/C_start.png")]
TAIL = ("c4.mp4", 0.0, 5.0, 1.25, "keys/D_start.png")   # appended after the end card, speed 1.25x

def load(fn):
    cap = cv2.VideoCapture(HD + fn); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f[:, :, ::-1])
    return fr, cap.get(cv2.CAP_PROP_FPS) or 24

def gains(clip0, key):
    k = np.asarray(Image.open(key).convert("RGB")).astype(np.float32); c = clip0.astype(np.float32)
    m = (k.mean(2) > 200) & (c.mean(2) > 200)
    return np.array([np.median(k[..., i][m]) / max(1, np.median(c[..., i][m])) for i in range(3)], np.float32)

def extract(fn, c0, c1, n, key, tag):
    fr, cf = load(fn); g = gains(fr[0], key); os.makedirs(HD + tag, exist_ok=True)
    for k in range(n):
        ct = c0 + (k + 0.5) / n * (c1 - c0); i = min(len(fr) - 1, int(ct * cf))
        im = np.clip(fr[i].astype(np.float32) * g, 0, 255).astype(np.uint8)
        if im.shape[:2] != (1920, 1080): im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
        Image.fromarray(im).save(f"{HD}{tag}/{k:04d}.jpg", quality=95)
    print(tag, n, "gain", g.round(3))

if os.environ.get("PREP") == "1":
    for j, (a, b, fn, c0, c1, key) in enumerate(WIN): extract(fn, c0, c1, int(round((b - a) * FPS)), key, f"w{j}")
    fn, c0, c1, sp, key = TAIL; extract(fn, c0, c1, int(round((c1 - c0) / sp * FPS)), key, "tail")

CUR = {"t": 0.0}
def hook(im, pi, fi):
    t = CUR["t"]
    for j, (a, b, *_ ) in enumerate(WIN):
        if a <= t < b:
            k = min(int((t - a) * FPS), int(round((b - a) * FPS)) - 1)
            return Image.open(f"{HD}w{j}/{k:04d}.jpg").convert("RGB")
    return sketch.post(im, pi, fi)
L.POST_SCENE = hook

def render(fi):
    t = fi / FPS
    if fi < L.NF:
        CUR["t"] = t; return V.render(fi)
    k = fi - L.NF
    a = np.asarray(Image.open(f"{HD}tail/{k:04d}.jpg").convert("RGB"), np.float32) + L.GRAIN[0]
    return np.clip(a, 0, 255).astype(np.uint8).tobytes()

def run(out):
    from multiprocessing import Pool
    ntail = len(os.listdir(HD + "tail")); total = L.NF + ntail
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for b in pool.imap(render, range(total), chunksize=8): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print("done", total / FPS)

if __name__ == "__main__" and "run" in ARGS:
    run(L.OUT + "bounce_bts_silent.mp4")
