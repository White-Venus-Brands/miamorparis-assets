"""7 Dec: re-time the Punjabi Jingle Bell track for santa_2hr_reel.mp4 (Tannay: no drop while it's just Santa,
the drop + 'jingle bells, jingle bells, jingle all the way' exactly when the packing starts).
Santa half (0-T1) gets only the calm intro, extended on the beat; the song's drop (4.46 s) lands on the cut at T1 = 8.84 s.
usage: python3 fix_audio.py SONG.wav VIDEO.mp4 OUT.mp4"""
import sys, wave, subprocess
import numpy as np
SONG, VID, OUT = sys.argv[1:4]
P, DROP, T1, FPS = .3978, 4.46, 221 / 25, 25
with wave.open(SONG) as w: SR = w.getframerate(); S = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
TOT = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VID], capture_output=True, text=True).stdout)
# seams sit a few ms before each transient (intro accent onset 1.24 s, drop onset 4.455 s)
ACC, DRP, PICK, BAR2 = 1.235, 4.45, .40, 4.455 - 4 * P
pieces = []; end = T1
for s0, s1 in [(ACC, DRP), (ACC, DRP), (PICK, ACC), (BAR2, DRP)]:   # built backwards from the cut
    pieces.insert(0, (end - (s1 - s0), s0, s1)); end -= s1 - s0
pieces.append((T1, DRP, DRP + TOT - T1 + .5))                       # drop on the cut, then the song runs on
n = int(TOT * SR); out = np.zeros((n, 2), np.float32); X = int(.015 * SR)
for t0, s0, s1 in pieces:
    a, b = int(round(s0 * SR)), int(round(s1 * SR)); seg = S[a:b + X].copy()
    i0 = int(round(t0 * SR))
    if i0 < 0: seg = seg[-i0:]; i0 = 0
    seg[:X] *= np.linspace(0, 1, X)[:, None]
    seg = seg[:n - i0]; out[i0:i0 + len(seg)] += seg
print("pieces", [(round(p[0], 3), round(p[1], 3), round(p[2], 3)) for p in pieces])
fi = int(.25 * SR); out[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(.6 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out *= 10 ** (-1 / 20) / np.abs(out).max()
with wave.open("/tmp/santa_a.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VID, "-i", "/tmp/santa_a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-shortest", "-movflags", "+faststart", OUT], check=True)
print("ok", TOT)
