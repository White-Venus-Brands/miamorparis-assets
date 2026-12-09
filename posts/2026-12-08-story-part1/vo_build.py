# Re-time The Banned Perfume parts to the ElevenLabs voiceover (George), karaoke words follow the voice.
import sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw

PART = int(sys.argv[1])
import story_lib as L
if PART == 1:
    import build_story as M; PLD = M.PL
elif PART == 2:
    import part2 as M; PLD = M.PL2
else:
    import part3 as M; PLD = M.PL3
from story_lib import ss

AL = json.load(open("/home/claude/miamorparis-assets/posts/2026-12-08-story-part1/vo_align.json"))[str(PART)]
ON = [l[1] for l in AL["lines"]]; OFF = [l[2] for l in AL["lines"]]
SHIFT, LEAD, TAIL = 0.3, 0.15, 1.9

# plate -> list of (line index, design offset seconds); text plates use their segs in order
ANCHOR = {1: {"phone": 0.65, "part2": 0.0, "end": 0.0},
          2: {"chat1": 0.9, "chat2": 0.9, "part2": 0.0, "end": 0.0},
          3: {"letter": 0.3, "letter2": 0.0, "theend": 0.0, "end": 0.0}}[PART]
if PART == 2:  # split the walk-out line so the veil drop lands on "…and walked out"
    PLD = [p if p[0] != "walkout" else ("walkout", 5, [(0, "She took off her veil…"), (2, "…and *walked out.*")]) for p in PLD]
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
def render(fi):
    t = fi / L.FPS; pi, lt = plate_at(t)
    xa, xd = WARP[pi]; td = float(np.interp(lt, xa, xd))
    name = PLD[pi][0]
    # draw with the design-time renderer for scene/cards, then our own text
    L.plate_at = lambda _t: (pi, td)
    saved = L.draw_text; L.draw_text = lambda img, p_, t_: draw_text_vo(img, p_, lt)
    try:
        return L.render(int(round((L.STARTS[pi] * L.BEAT + td) * L.FPS)))
    finally:
        L.draw_text = saved; L.plate_at = _orig_plate_at

def run(out):
    from multiprocessing import Pool
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L.W}x{L.H}", "-r", str(L.FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for b in pool.imap(render, range(L.NF), chunksize=8): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "plan":
        for i, (n, b, s) in enumerate(PLD): print(f"{starts[i]:6.2f} {ends[i]-starts[i]:5.2f} {n:9s} warp {list(np.round(WARP[i][0],2))}->{list(np.round(WARP[i][1],2))}")
        print("TOTAL", TOT)
    elif len(sys.argv) > 2 and sys.argv[2] == "stills":
        for tt in [float(x) for x in sys.argv[3:]]:
            Image.frombytes("RGB", (L.W, L.H), render(int(tt * L.FPS))).save(f"/tmp/vo{PART}_{tt:05.2f}.jpg", quality=85)
    else:
        run(L.OUT + f"story_p{PART}_vo_silent.mp4"); print("done", TOT)
