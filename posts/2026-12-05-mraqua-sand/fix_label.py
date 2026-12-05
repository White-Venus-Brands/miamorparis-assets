"""The AI video misspelled the label: 'extrait de parfon'. Find the label in every frame (template match on the
'Mr Aqua' script, multi-scale), paint out the wrong line and set 'extrait de parfum' in its place.
Patches WORK/src/*.jpg in place (originals kept in WORK/src_orig/). Usage: python3 fix_label.py WORKDIR"""
import os, shutil, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WORK = sys.argv[1].rstrip("/") + "/"; SRC = WORK + "src/"; ORIG = WORK + "src_orig/"
if not os.path.isdir(ORIG): shutil.copytree(SRC, ORIG)
fs = sorted(os.listdir(ORIG)); ref = cv2.imread(ORIG + fs[-1])
TPL = (330, 1240, 700, 1372)            # 'Mr Aqua' script box on the last frame
TXT = (378, 1376, 622, 1424)            # 'extrait de parfon' box on the last frame
tpl = cv2.cvtColor(ref[TPL[1]:TPL[3], TPL[0]:TPL[2]], cv2.COLOR_BGR2GRAY)
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf"
log = []
for f in fs:
    img = cv2.imread(ORIG + f); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); best = (0, None, None)
    sm = cv2.resize(g, None, fx=.5, fy=.5)
    for s in np.arange(.5, 1.16, .025):
        t = cv2.resize(tpl, None, fx=s * .5, fy=s * .5)
        if t.shape[0] >= sm.shape[0] or t.shape[1] >= sm.shape[1]: continue
        r = cv2.matchTemplate(sm, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]: best = (mv, s, (ml[0] * 2, ml[1] * 2))
    score, s, loc = best; s = float(s) if s is not None else s
    if score < .8: shutil.copy(ORIG + f, SRC + f); log.append((f, round(score, 2), None)); continue
    ox, oy = loc[0] - TPL[0] * s, loc[1] - TPL[1] * s                     # last-frame coords -> this frame
    x0, y0, x1, y1 = [int(v) for v in (TXT[0] * s + ox, TXT[1] * s + oy, TXT[2] * s + ox, TXT[3] * s + oy)]
    pad = max(4, int(9 * s)); x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    if x0 < 0 or y1 >= img.shape[0]: shutil.copy(ORIG + f, SRC + f); continue
    # paint out: rebuild the box from the label rows just above and below it (smooth gradient)
    top = img[y0 - 6:y0 - 1, x0:x1].astype(np.float32).mean(0); bot = img[y1 + 1:y1 + 6, x0:x1].astype(np.float32).mean(0)
    sand = None
    if np.abs(top.mean(0) - bot.mean(0)).max() > 40:          # bottom of the label still in the sand: only fix the part above it
        box = img[y0:y1, x0:x1].astype(np.float32)
        dt = np.abs(box - top.mean(0)).sum(2); db = np.abs(box - bot.mean(0)).sum(2)
        sand = (db < dt).astype(np.uint8); sand = cv2.morphologyEx(sand, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        for x in range(sand.shape[1]):                          # sand is everything below its first row in each column
            ys_ = np.where(sand[:, x])[0]
            if len(ys_): sand[ys_.min():, x] = 1
        bot = top
    # paint out only the old letters: dark strokes against the label, inpainted from the label around them
    box = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.medianBlur(img[y0:y1, x0:x1], 2 * max(3, int(7 * s)) + 1); bgg = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ink = ((bgg - box) > 10).astype(np.uint8); ink = cv2.dilate(ink, np.ones((3, 3), np.uint8), iterations=max(1, int(2 * s)))
    if sand is not None: ink[sand == 1] = 0
    m = np.zeros(img.shape[:2], np.uint8); m[y0:y1, x0:x1] = ink * 255
    out = cv2.inpaint(img, m, max(3, int(5 * s)), cv2.INPAINT_TELEA); keep = img[y0:y1, x0:x1].copy()
    if sand is not None: out[y0:y1, x0:x1][sand == 1] = keep[sand == 1]
    # the right text, same box, same ink
    pil = Image.fromarray(out[..., ::-1]).convert("RGBA"); fh = max(8, int(36 * s)); font = ImageFont.truetype(FONT, fh)
    txt = "extrait de parfum"; tw = ImageDraw.Draw(pil).textlength(txt, font=font); target = (TXT[2] - TXT[0]) * s
    font = ImageFont.truetype(FONT, max(8, int(fh * target / tw)))
    lay = Image.new("RGBA", pil.size); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), txt, font=font); cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=font, fill=(58, 52, 34, 225))
    lay = lay.filter(ImageFilter.GaussianBlur(float(.45 * s + .2)))
    if sand is not None:
        a = np.asarray(lay.getchannel("A")).copy(); a[y0:y1, x0:x1][sand == 1] = 0; lay.putalpha(Image.fromarray(a))
    pil.alpha_composite(lay)
    cv2.imwrite(SRC + f, np.asarray(pil.convert("RGB"))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95]); log.append((f, round(score, 2), round(s, 2)))
print(len([l for l in log if l[2]]), "patched;", [l for l in log if not l[2]][:5], "...", log[-3:])
