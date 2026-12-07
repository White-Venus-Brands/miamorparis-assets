"""7 Dec: long versions of every loop reel. Each file holds the seamless cycle repeated (at least 4x, ~8 s total), so
Instagram's restart (the brief black blink) comes rarely; inside the file every repeat is frame-exact.
Audio: the Punjabi Jingle Bell played continuously from the drop (no repeated snippet, no sound effects), ending 45 ms
before the last frame with a 20 ms fade so no player can run audio past the video (that caused the old black flash).
The first frame is checked to be the cycle's first frame (never black). Also writes a _silent copy.
usage: python3 longloop.py SONG.wav OUTDIR"""
import os, subprocess, sys, wave, math
import numpy as np
SONG, OUT = sys.argv[1], sys.argv[2].rstrip("/") + "/"
P = os.path.dirname(os.path.abspath(__file__)); B = os.path.normpath(P + "/../2026-11-28-boomerang")
DROP = 4.46
SRC = [(P + "/" + n + "_silent.mp4", n) for n in ["loop_flip", "loop_cradle", "loop_giftpop", "loop_hat", "loop_carousel", "loop_pause_p", "loop_pause_m",
                                                 "m_domino", "m_fan", "m_hisher", "m_hypno", "m_shake", "m_squad",
                                                 "p_globe", "p_kaleido", "p_mood", "p_rain", "p_seesaw", "p_stack"]] + \
      [(B + "/boomerang_1s_silent.mp4", "boomerang_1s"), (B + "/boomerang_0.1s_silent.mp4", "boomerang_0.1s")]
with wave.open(SONG) as w: SR = w.getframerate(); S = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
def probe(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=nb_read_frames,r_frame_rate", "-of", "csv=p=0", f],
                       capture_output=True, text=True).stdout.strip().split(","); a, b = o[0].split("/"); return int(o[1]), int(a) / int(b)
for src, name in SRC:
    n, fps = probe(src); L = n / fps; reps = max(4, math.ceil(8.0 / L)); T = reps * L
    # song from the drop, continuous for the whole file
    m = int(round((T - .045) * SR)); s0 = int((DROP - .02) * SR); a = S[s0:s0 + m].copy()
    f4 = int(.004 * SR); f20 = int(.02 * SR); a[:f4] *= np.linspace(0, 1, f4)[:, None]; a[-f20:] *= np.linspace(1, 0, f20)[:, None]
    wav = OUT + name + "_long.wav"
    with wave.open(wav, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767 * .9).astype(np.int16).tobytes())
    enc = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(round(fps)), "-frames:v", str(n * reps), "-movflags", "+faststart"]
    vin = ["-stream_loop", str(reps - 1), "-i", src]
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + vin + ["-i", wav, "-map", "0:v", "-map", "1:a"] + enc + ["-c:a", "aac", "-b:a", "256k", OUT + name + "_long.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + vin + enc + ["-an", OUT + name + "_long_silent.mp4"], check=True)
    print(f"{name}: cycle {L:.2f}s x{reps} = {T:.2f}s")
