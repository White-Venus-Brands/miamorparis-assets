"""Re-cut a film (build_r1/r2/r3) to one of Tannay's Pixabay tracks: every shot length snapped to the track's
half-beats, a chosen cut pinned to a chosen moment of the song (build-up / drop), music only (no sound effects).
usage: python3 render_music.py r1|r2|r3 OUTDIR"""
import sys, os, subprocess, importlib
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
WHICH, OUT = sys.argv[1], sys.argv[2].rstrip("/") + "/"
U = "/mnt/user-data/uploads/"
# track, beat period, a known beat (s), cut index to pin, song moment for it, output name
CFG = {"r1": (U + "694e99be-krasnoshchok-reels-reels-music-642434.mp3", .7225, 15.018, 7, 15.743, "collection_gold_music.mp4"),
       "r2": (U + "26d56d43-zephiramusic-lofi-reel-588906.mp3", .667, 9.497, 3, 12.161, "derossa_dark_music.mp4"),
       "r3": (U + "f5ad0808-echoes_of_lumen-reel-exciting-instagram-trend-vibe-589275.mp3", .4635, 12.895, 4, 12.895, "mraqua_rain_music.mp4")}
SONG, B, ANCH, PIN, MOMENT, NAME = CFG[WHICH]
sys.argv = [sys.argv[0], OUT]
M = importlib.import_module("build_" + WHICH)
old = M.CUTS; hb = B / 2
dur = [max(2, round((b - a) / hb)) * hb for a, b in zip(old, old[1:])]
cuts = [0.0]
for d in dur: cuts.append(round(cuts[-1] + d, 4))
S = MOMENT - cuts[PIN]                      # song time at video t=0
M.CUTS, M.TOTAL = cuts, cuts[-1]
print(WHICH, "cuts", [round(c, 2) for c in cuts], "song start", round(S, 3), "total", round(cuts[-1], 2))
fo = 1.4
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, S):.3f}", "-t", f"{M.TOTAL:.3f}", "-i", SONG, "-af",
                f"afade=t=in:st=0:d=0.12,afade=t=out:st={M.TOTAL - fo:.3f}:d={fo}", "-ar", "48000", "-ac", "2", OUT + WHICH + "_song.wav"], check=True)
n = int(round(M.TOTAL * M.FPS)); tmp = OUT + WHICH + "_mv.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}", "-r", str(M.FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(M.frame(i / M.FPS).tobytes())
p.stdin.close(); p.wait()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", OUT + WHICH + "_song.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-shortest", "-movflags", "+faststart", OUT + NAME], check=True)
print("done", NAME)
