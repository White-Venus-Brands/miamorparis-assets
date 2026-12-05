"""Half 1 from the AI-cleaned Christmas stockroom edit, as Tannay chose (5 Dec 18:40): whole clip, 24->25 fps, 8.84 s,
with the same text as before ('SANTA'S LIST THIS YEAR: too long.' then 'SANTA'S BUSY.' on the song's drop).
Usage: python3 build_ai_half1.py SRC_FRAMES OUT_FRAMES"""
import os, sys
from PIL import Image
SRC, OUT = [a.rstrip("/") + "/" for a in sys.argv[1:3]]
D = os.path.dirname(os.path.abspath(__file__)) + "/"; R = os.path.normpath(D + "../..") + "/"
sys.path.insert(0, R + "posts/2026-11-27-jingle-shorts"); _a = sys.argv; sys.argv = [_a[0], OUT, "santa"]
import build_jingle as J
sys.argv = _a
fs = sorted(os.listdir(SRC)); N = int(round((J.DR[0] + 11 * J.P) * J.FPS))
for i in range(N):
    t = i / J.FPS; im = Image.open(SRC + fs[min(int(t * 24), len(fs) - 1)]).convert("RGBA")
    if t < 1.9: J.popt(im, 300, "SANTA'S LIST THIS YEAR:", t - .1, J.MS(72))
    if 1.0 <= t < 4.4: J.popt(im, 400, "too long.", t - 1.0, J.BOD(96), J.GOLD2)
    if t >= J.DR[0]: J.popt(im, 300, "SANTA'S BUSY.", t - J.DR[0], J.MS(96), J.GOLD)
    im.convert("RGB").save(OUT + f"{i:04d}.jpg", quality=93)
print("ok", N)
