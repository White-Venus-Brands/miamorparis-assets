# Re-time The Banned Perfume parts to the ElevenLabs voiceover (George), karaoke words follow the voice.
import sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts")
import story_lib as L
import importlib, os
M = importlib.import_module(os.environ['MOD']); PLD = M.PL
HOOK = os.environ.get('HOOK', '')
if os.environ.get('ALT0'):
    n0, b0, s0 = PLD[0]; PLD = [(n0, b0, [(s0[0][0], os.environ['ALT0'])] + list(s0[1:]))] + list(PLD[1:])
from story_lib import ss
import os
import sketch, cv2
SK = True

AL = json.load(open(os.environ["ALIGN"]))
ON = [l[1] for l in AL["lines"]]; OFF = [l[2] for l in AL["lines"]]
SHIFT, LEAD, TAIL = 0.3, 0.15, 1.9

# plate -> list of (line index, design offset seconds); text plates use their segs in order
ANCHOR = {"aend": 0.6}
li = 0; PMAP = []
for name, beats, segs in PLD:
    if segs:
        m = [(li + k, o * L.BEAT) for k, (o, _) in enumerate(segs)]; li += len(segs)
    else:
        m = [(li, ANCHOR[name])]; li += 1
    PMAP.append(m)
assert li == len(ON), (li, len(ON))

starts = []
for m in PMAP:
    k, d = m[0]; starts.append(max(0.0, ON[k] + SHIFT - d - LEAD))
starts[0] = 0.0
TOT = OFF[-1] + SHIFT + TAIL
ends = starts[1:] + [TOT]
WARP = []; SEGT = []
for i, (name, beats, segs) in enumerate(PLD):
    Dd = beats * L.BEAT; Da = ends[i] - starts[i]
    xa = [0.0]; xd = [0.0]
    for (k, d) in PMAP[i][1:] if segs else []:
        a = ON[k] + SHIFT - starts[i]
        if a > xa[-1] + 0.05 and d > xd[-1] + 0.05: xa.append(a); xd.append(d)
    if segs and len(PMAP[i]) == 1:
        pass
    if not segs:  # anchor plate: line onset maps to its design offset
        k, d = PMAP[i][0]; a = ON[k] + SHIFT - starts[i]
        if a > 0.05 and d > 0.05: xa.append(a); xd.append(d)
    xa.append(max(Da, xa[-1] + 0.05)); xd.append(max(Dd, xd[-1] + 0.05))
    WARP.append((np.array(xa), np.array(xd)))
    SEGT.append([(ON[k] + SHIFT - starts[i], OFF[k] - ON[k]) for (k, d) in PMAP[i]] if segs else [])

L.setup(PLD)
L.NF = int(round(TOT * L.FPS))

def plate_at(t):
    for i in range(len(starts) - 1, -1, -1):
        if t >= starts[i] - 1e-6: return i, t - starts[i]
    return 0, t

def draw_text_vo(img, pi, t):
    Ly = L.LAYOUTS[pi]
    if not Ly: return
    d = ImageDraw.Draw(img, "RGBA"); f = L.BOD(L.TFS)
    segs = SEGT[pi]; boffs = sorted(set(w[4] for w in Ly))
    words_by = {}
    for w in Ly: words_by.setdefault(w[4], []).append(w)
    for si, bo in enumerate(boffs):
        ws = words_by[bo]; on, dur = segs[si]
        lens = [len(w[2]) + 1 for w in ws]; tot = sum(lens); acc = 0
        for (x, y, wd, gold, _), ln in zip(ws, lens):
            t0 = on + dur * acc / tot - 0.06; acc += ln
            u = ss((t - t0) / 0.18)
            if u <= 0: continue
            col = (L.GOLDT if gold else L.INK) + (int(255 * u),); yy = y + (1 - u) * 10
            if "-" in wd:
                xx = x
                for j, part in enumerate(wd.split("-")):
                    if j: d.text((xx, yy), "-", font=L.BOD(L.TFS, 500, 11), fill=col, anchor="lm"); xx += f.getlength("-")
                    d.text((xx, yy), part, font=f, fill=col, anchor="lm"); xx += f.getlength(part)
            else:
                d.text((x, yy), wd, font=f, fill=col, anchor="lm")

_orig_plate_at = L.plate_at
CUR = {"z": 1.0}
def post_punch(im, pi, fi):
    im = sketch.post(im, pi, fi)
    z = CUR["z"]; S_ = 0.82  # Instagram safe zone: shrink scene toward (540, 880)
    a = np.asarray(im); h, w = a.shape[:2]; cx, cy = w / 2, 1150
    M2 = np.float32([[S_ * z, 0, S_ * cx * (1 - z) + 540 * (1 - S_)], [0, S_ * z, S_ * cy * (1 - z) + 880 * (1 - S_)]])
    from PIL import Image as _I
    return _I.fromarray(cv2.warpAffine(a, M2, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
L.POST_SCENE = post_punch
GLOBAL_LINE = []
for i, m in enumerate(PMAP):
    for k, d in m: GLOBAL_LINE.append(ON[k] + SHIFT)
def line_idx(t):
    n = 0
    for x in GLOBAL_LINE:
        if t >= x - 0.02: n += 1
    return n
def render(fi):
    t = fi / L.FPS; pi, lt = plate_at(t)
    xa, xd = WARP[pi]; td = float(np.interp(lt, xa, xd))
    name = PLD[pi][0]
    # draw with the design-time renderer for scene/cards, then our own text
    L.plate_at = lambda _t: (pi, td)
    n = line_idx(t); since = t - (GLOBAL_LINE[n - 1] if n else 0)
    base = 1.0 if n % 2 == 0 else 1.045
    CUR["z"] = base + 0.025 * math.exp(-since / 0.09) if n else 1.0
    saved = L.draw_text; L.draw_text = lambda img, p_, t_: draw_text_vo(img, p_, lt)
    try:
        b = L.render(int(round((L.STARTS[pi] * L.BEAT + td) * L.FPS)))
        a = np.frombuffer(b, np.uint8).reshape(L.H, L.W, 3).copy()
        x = int(L.W * min(1, t / TOT))
        a[0:10, :] = (226, 220, 206); a[0:10, :x] = L.GOLD
        hend = OFF[0] + SHIFT + 0.25
        if HOOK and t < hend + 0.3:
            al = 1.0 if t < hend else 1 - (t - hend) / 0.3
            a = hook_card(a, al)
        if t > TOT - 0.45:
            f0 = first_frame(); w = min(1.0, (t - (TOT - 0.45)) / 0.45)
            a = cv2.addWeighted(a, 1 - w, f0, w, 0)
        return a.tobytes()
    finally:
        L.draw_text = saved; L.plate_at = _orig_plate_at

_F0 = {}
def first_frame():
    if "f" not in _F0: _F0["f"] = np.frombuffer(render(0), np.uint8).reshape(L.H, L.W, 3).copy()
    return _F0["f"]

def hook_card(a, al):
    im = Image.fromarray(a); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    lines = HOOK.split("|"); f = L.MON(70, "ExtraBold")
    wmax = max(f.getlength(s) for s in lines); h = 92 * len(lines)
    cy = 760; x0, x1 = L.W / 2 - wmax / 2 - 44, L.W / 2 + wmax / 2 + 44
    A = int(255 * al)
    d.rounded_rectangle([x0, cy - h / 2 - 30, x1, cy + h / 2 + 30], 28, fill=(250, 240, 214, A), outline=L.INK + (A,), width=7)
    for i, s in enumerate(lines):
        d.text((L.W / 2, cy - h / 2 + 46 + i * 92), s, font=f, fill=(L.RED if i == len(lines) - 1 else L.INK) + (A,), anchor="mm")
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    return np.asarray(im).copy()

def run(out):
    from multiprocessing import Pool
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L.W}x{L.H}", "-r", str(L.FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for b in pool.imap(render, range(L.NF), chunksize=8): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "plan":
        for i, (n, b, s) in enumerate(PLD): print(f"{starts[i]:6.2f} {ends[i]-starts[i]:5.2f} {n:9s} warp {list(np.round(WARP[i][0],2))}->{list(np.round(WARP[i][1],2))}")
        print("TOTAL", TOT)
    elif len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in [float(x) for x in sys.argv[2:]]:
            Image.frombytes("RGB", (L.W, L.H), render(int(tt * L.FPS))).save(f"/tmp/vob_{tt:05.2f}.jpg", quality=85)
    else:
        run(os.environ["OUT"]); print("done", TOT)
