# Hand-drawn look: line boil on threes + rough edges + marker texture, applied to drawn scenes only.
import numpy as np, cv2
from PIL import Image
W, H = 1080, 1920
def _field(seed, gw, gh, amp):
    r = np.random.default_rng(seed)
    a = r.normal(0, 1, (gh, gw)).astype(np.float32); b = r.normal(0, 1, (gh, gw)).astype(np.float32)
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC) * amp, cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC) * amp
N = 6
COARSE = [_field(100 + i, 18, 32, 1.7) for i in range(N)]
FINE = [_field(200 + i, 90, 160, 0.38) for i in range(N)]
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
TEX = [np.random.default_rng(300 + i).normal(0, 1, (H, W)).astype(np.float32) for i in range(N)]
def post(im, pi, fi, every=3):
    b = (fi // every) % N
    cx, cy = COARSE[b]; fx, fy = FINE[b]
    a = np.asarray(im)
    out = cv2.remap(a, GX + cx + fx, GY + cy + fy, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    o = out.astype(np.float32)
    lum = o.mean(axis=2, keepdims=True)
    ink = np.clip((170 - lum) / 120, 0, 1)            # how "inked" a pixel is
    o += (ink * TEX[b][..., None] * 14)                # marker/pencil grain inside strokes
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
