"""Soft calm bed for the chakra candle reel: 120 bpm grid (beat 0.5 s), pad + felt pluck + soft kick from the animation on,
whoosh at 15.95 s and a chime swell at 17.5 s. Writes WORK/music.wav (48 kHz stereo)."""
import numpy as np, wave, sys
SR = 48000; DUR = 22.0; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
def note(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, a):
    y = np.empty_like(x); s = 0.
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
CH = [[53, 57, 60, 64], [57, 60, 64, 67], [50, 53, 57, 60, 64], [48, 52, 55, 59]]  # Fmaj7 Am7 Dm9 Cmaj7
L = np.zeros(N); R = np.zeros(N)
# pad: each chord 2 s, slow attack
for k in range(11):
    c = CH[k % 4]; s0 = k * 2.0; i0 = int(s0 * SR); i1 = min(N, int((s0 + 2.6) * SR)); tt = t[i0:i1] - s0
    env = np.minimum(1, tt / .6) * np.minimum(1, np.maximum(0, (2.6 - tt) / .8))
    for m in c:
        f = note(m)
        for d, pan in [(-.08, .3), (.08, .7)]:
            w = np.sin(2 * np.pi * f * (1 + d / 100) * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt) + .12 * np.sin(2 * np.pi * 3 * f * tt)
            L[i0:i1] += w * env * .018 * (1 - pan) * 2; R[i0:i1] += w * env * .018 * pan * 2
# pluck arpeggio on 8ths (0.25 s)
for j in range(int(DUR / .25)):
    s0 = j * .25; c = CH[int(s0 // 2) % 4]; m = c[[0, 2, 1, 3, 2, 1, 3, 2][j % 8] % len(c)] + 12
    if s0 > 21.0: break
    i0 = int(s0 * SR); i1 = min(N, i0 + int(1.2 * SR)); tt = t[i0:i1] - s0; f = note(m)
    w = (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 9)) * np.exp(-tt * 4.5) * np.minimum(1, tt / .004)
    g = .05 if j % 2 == 0 else .032; pan = .35 + .3 * ((j * 3) % 5) / 4
    L[i0:i1] += w * g * (1 - pan) * 2; R[i0:i1] += w * g * pan * 2
# soft kick + shaker from 7.5 s to 17.5 s
for j in range(int(7.5 / .5), int(17.5 / .5)):
    s0 = j * .5; i0 = int(s0 * SR)
    if j % 2 == 0:
        i1 = i0 + int(.35 * SR); tt = t[i0:i1] - s0; f = 55 + 70 * np.exp(-tt * 30)
        k = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * .22; L[i0:i1] += k; R[i0:i1] += k
    i1 = i0 + int(.09 * SR); tt = t[i0:i1] - s0; s = rng.standard_normal(len(tt)); s = s - lp(s, .25)
    s *= np.exp(-tt * 45) * .035; si = i0 + int(.25 * SR); L[si:si + len(s)] += s * .7; R[si:si + len(s)] += s
# whoosh 15.95
i0 = int(15.55 * SR); n = int(.7 * SR); tt = np.arange(n) / SR; s = rng.standard_normal(n)
env = np.sin(np.pi * np.clip(tt / .7, 0, 1)) ** 2; ws = lp(s, .08) * env * .5; L[i0:i0 + n] += ws; R[i0:i0 + n] += ws
# chime swell at 17.5
for m, d in [(77, 0), (81, .06), (84, .12), (89, .18)]:
    i0 = int((17.5 + d) * SR); i1 = min(N, i0 + int(3.5 * SR)); tt = t[i0:i1] - 17.5 - d; f = note(m)
    w = (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 3)) * np.exp(-tt * 1.4) * .05
    L[i0:i1] += w; R[i0:i1] += w
x = np.stack([L, R], 1); fade = np.minimum(1, np.minimum(t / .05, (DUR - t) / 1.2))[:, None]; x *= fade
x = x / np.abs(x).max() * .8
with wave.open(sys.argv[1] + "/music.wav", "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
print("ok")
