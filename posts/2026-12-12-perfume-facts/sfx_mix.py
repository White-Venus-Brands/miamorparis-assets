# Mix voice + music + timed SFX into a finished episode.  usage: sfx_mix.py EP TAG MUSIC_START
import json, subprocess, sys, re
EP, TAG, MS = sys.argv[1], sys.argv[2], float(sys.argv[3])
D = "/home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts/"
SHIFT = 0.3
L = json.load(open(f"/tmp/{TAG}_tight.json"))["lines"]
ON = [l[1] + SHIFT for l in L]; OFF = [l[2] + SHIFT for l in L]
def at(i, d=0.0): return ON[i] + d
def frac(i, f): return ON[i] + (OFF[i] - ON[i]) * f

# (sfx, time, gain, max_len)
if EP == "1":
    EV = [("cash_register", OFF[0] - 0.35, .55, 1.5), ("wet_squishy", OFF[1] - 0.1, .6, 1.0), ("sparkle_shimmer", at(2, .1), .35, 1.5),
          ("handcuffs_click", at(3, .4), .6, 1.0), ("crunchy_crack", frac(4, .45), .7, 1.0), ("deep_underwater", at(5, .3), .55, 1.5),
          ("marker_scribbli", at(8, 1.75), .6, 1.0), ("soft_magical", frac(9, .6), .45, 1.5), ("ocean_water", at(10, -.2), .4, 3.0),
          ("sparkle_shimmer", frac(11, .7), .35, 1.5), ("wooden_fishing", at(12, -.2), .4, 3.0), ("money_counting", at(14, .2), .5, 2.5),
          ("three_quick", at(15, 0.0), .55, 1.5), ("phone_screen", frac(16, .68), .55, 1.5), ("heavy_rubber", at(18, .05), .65, 1.0),
          ("bubbling_liquid", at(20, 0.0), .4, 2.5), ("sparkle_shimmer", at(21, .1), .35, 1.5)]
elif EP == "2":
    EV = [("perfume_spray", at(0, .2), .5, .6), ("perfume_spray", at(0, .9), .45, .6), ("clock_ticking", at(1, 0), .35, 1.3),
          ("keyboard_key", frac(2, .12), .6, 1.0), ("elevator_arriva", at(3, -.1), .5, 1.0), ("soft_magical", at(4, .4), .4, 1.5),
          ("descending_powe", frac(6, .45), .5, 1.5), ("sparkle_shimmer", at(8, .1), .35, 1.5), ("cash_register", frac(9, .6), .45, 1.5)]
    EV += [("perfume_spray", at(10, .1 + k * 0.36), .45 - k * 0.02, .55) for k in range(8)]
    EV += [("elevator_arriva", at(11, 0), .4, 1.0), ("phone_screen", frac(12, .68), .55, 1.5), ("coffee_beans", at(13, 0), .5, 1.5),
           ("game_show", at(14, .25), .5, 1.0), ("soft_magical", at(14, 1.0), .4, 1.5), ("door_opening", at(15, .3), .5, 2.0),
           ("clock_ticking", at(16, -.2), .35, 1.2), ("sparkle_shimmer", at(16, .8), .4, 1.5), ("soft_magical", at(18, 0), .4, 1.5),
           ("sparkle_shimmer", at(19, .1), .35, 1.5)]
elif EP == "4":
    EV = [("perfume_spray", at(0, .6), .5, .6), ("clock_ticking", at(1, 0), .35, 1.2), ("sizzling_heat", at(2, -.1), .3, 1.6),
          ("wet_squishy", at(4, .3), .35, .8), ("soft_magical", at(5, 0), .4, 1.5), ("sparkle_shimmer", at(7, 0), .35, 1.5),
          ("game_show", frac(8, .6), .35, .8), ("sparkle_shimmer", frac(9, .6), .35, 1.5), ("wet_squishy", at(10, .2), .45, 1.0),
          ("perfume_spray", at(11, .3), .5, .6), ("sparkle_shimmer", frac(12, .5), .35, 1.5), ("phone_screen", frac(13, .68), .55, 1.5),
          ("soft_magical", at(14, 0), .45, 1.5), ("sparkle_shimmer", at(15, .1), .35, 1.5)]
elif EP == "5":
    EV = [("gentle_rain", at(0, -.1), .45, 2.5), ("sparkle_shimmer", at(1, 0), .4, 1.5), ("gentle_rain", at(2, 0), .45, 2.5),
          ("soft_magical", at(3, .2), .45, 1.5), ("bubbling_liquid", at(4, 0), .3, 2.0), ("ocean_water", at(5, -.1), .3, 2.5),
          ("soft_magical", frac(5, .75), .4, 1.5), ("gentle_rain", at(6, 0), .4, 2.5), ("ocean_water", at(8, 0), .3, 2.5),
          ("wood_fire", at(9, -.1), .45, 3.0), ("bubbling_liquid", frac(9, .5), .3, 2.0), ("soft_magical", at(10, 0), .4, 1.5),
          ("clock_ticking", at(11, 0), .4, 1.8), ("sparkle_shimmer", at(12, 0), .4, 1.5), ("phone_screen", frac(13, .68), .55, 1.5),
          ("gentle_rain", at(14, 0), .4, 2.5), ("soft_magical", at(15, 0), .45, 1.5), ("sparkle_shimmer", at(16, .1), .35, 1.5)]
elif EP == "7":
    EV = [("cash_register", OFF[0] - 0.35, .5, 1.5), ("descending_powe", at(1, .3), .4, 1.5), ("sparkle_shimmer", at(2, .1), .3, 1.5),
          ("wet_squishy", at(3, .2), .4, .9), ("bubbling_liquid", at(4, 0), .35, 2.0), ("sparkle_shimmer", at(5, 0), .4, 1.5),
          ("soft_magical", frac(6, .7), .4, 1.5), ("soft_magical", at(8, .3), .4, 1.5), ("coffee_beans", at(10, 0), .45, 1.5),
          ("soft_magical", frac(11, .4), .45, 1.5), ("heavy_rubber", at(12, 0), .6, 1.0), ("sparkle_shimmer", frac(13, .8), .35, 1.5),
          ("phone_screen", frac(14, .68), .55, 1.5), ("soft_magical", at(16, 0), .45, 1.5), ("wood_fire", at(17, -.1), .3, 2.0),
          ("sparkle_shimmer", at(18, .1), .35, 1.5)]
elif EP == "6":
    EV = [("perfume_spray", at(0, .1), .45, .6), ("tape_rewinding", at(1, 0), .5, 1.5), ("sizzling_heat", at(2, 0), .25, 1.2),
          ("perfume_spray", at(3, .2), .45, .6), ("soft_magical", frac(5, .7), .4, 1.5), ("fingerprint_sca", at(6, 0), .35, 1.8),
          ("soft_magical", at(7, 0), .4, 1.5), ("sparkle_shimmer", frac(8, .5), .4, 1.5), ("clock_ticking", at(9, 0), .3, 1.3),
          ("soft_magical", at(10, 0), .45, 1.5), ("busy_crowd", at(11, -.2), .35, 3.0), ("soft_magical", frac(12, .3), .45, 1.5),
          ("phone_screen", frac(13, .68), .55, 1.5), ("sparkle_shimmer", at(14, .1), .35, 1.5)]
elif EP == "8":
    EV = [("perfume_spray", at(0, .3), .45, .6), ("soft_magical", frac(1, .6), .4, 1.5), ("sparkle_shimmer", at(2, .4), .35, 1.5),
          ("marker_scribbli", at(3, .2), .45, 1.0), ("game_show", frac(4, .7), .45, 1.0), ("crunchy_crack", at(5, .6), .55, 1.0),
          ("sparkle_shimmer", at(6, .3), .3, 1.5), ("cash_register", frac(7, .5), .45, 1.5), ("heavy_rubber", at(8, 0), .6, 1.0),
          ("bubbling_liquid", at(9, 0), .35, 2.0), ("elevator_arriva", at(10, 0), .45, 1.0), ("perfume_spray", at(11, .2), .45, .6),
          ("phone_screen", frac(12, .68), .55, 1.5), ("soft_magical", at(13, 0), .45, 1.5), ("sparkle_shimmer", at(16, .1), .35, 1.5)]
elif EP == "9":
    EV = [("soft_magical", at(0, .2), .4, 1.5), ("clock_ticking", at(0, .7), .3, 1.2), ("descending_powe", at(1, .3), .4, 1.5),
          ("sparkle_shimmer", at(2, 0), .35, 1.5), ("ocean_water", at(4, -.1), .35, 2.5), ("descending_powe", frac(5, .6), .4, 1.5),
          ("clock_ticking", at(6, 0), .35, 1.8), ("tape_rewinding", at(7, 0), .45, 1.2), ("soft_magical", frac(8, .6), .45, 1.5),
          ("sparkle_shimmer", frac(8, .9), .35, 1.5), ("three_quick", at(9, .2), .45, 1.5), ("cash_register", frac(10, .6), .45, 1.5),
          ("phone_screen", frac(11, .68), .55, 1.5), ("soft_magical", at(13, 0), .45, 1.5), ("sparkle_shimmer", at(15, .1), .35, 1.5)]
else:
    EV = [("sparkle_shimmer", at(0, .1), .35, 1.5), ("game_show", frac(1, .7), .45, 1.0), ("gentle_rain", at(2, -.1), .45, 2.5),
          ("mechanical_gaug", at(3, 0), .5, 1.5), ("heavy_rubber", at(4, 0), .6, 1.0), ("clock_ticking", at(5, 0), .35, 2.0),
          ("sparkle_shimmer", at(7, 0), .35, 1.5), ("soft_magical", at(8, 0), .4, 1.5), ("sizzling_heat", at(9, -.1), .4, 2.0),
          ("sparkle_shimmer", at(12, .2), .35, 1.5), ("fingerprint_sca", at(13, 0), .45, 2.0), ("soft_magical", at(15, 0), .45, 1.5),
          ("sparkle_shimmer", at(16, .1), .4, 1.5), ("phone_screen", frac(17, .68), .55, 1.5), ("sparkle_shimmer", at(18, .1), .35, 1.5)]

def peak(f):
    o = subprocess.run(["ffmpeg", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"max_volume: (-?[\d.]+) dB", o).group(1))
PK = {}
vid = f"/tmp/{TAG}_silent.mp4"
T = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid]))
if TAG.endswith("O"): EV = EV + [("soft_magical", T - 3.0, .45, 1.5)]
ins = ["-i", vid, "-i", f"/tmp/{TAG}_tight.wav", "-ss", str(MS), "-t", str(T), "-i", D + "../../assets/music/zephira-lofi-reel.mp3"]
fc = [f"[1:a]adelay={int(SHIFT*1000)}:all=1,volume=1.5,aresample=48000,aformat=channel_layouts=stereo[v]",
      f"[2:a]volume=0.2,afade=t=in:st=0:d=0.1,afade=t=out:st={T-1.7:.2f}:d=1.7,aresample=48000,aformat=channel_layouts=stereo[m]"]
mix = ["[v]", "[m]"]
for j, (n, t, g, mx) in enumerate(EV):
    f = D + "sfx/" + n + ".mp3"
    if f not in PK: PK[f] = peak(f)
    gain = g * 10 ** ((-3 - PK[f]) / 20)
    ins += ["-i", f]; k = 3 + j; t = max(0.0, t)
    fc.append(f"[{k}:a]atrim=0:{mx},afade=t=out:st={max(0, mx - 0.25):.2f}:d=0.25,volume={gain:.3f},aresample=48000,aformat=channel_layouts=stereo,adelay={int(t*1000)}:all=1[s{j}]")
    mix.append(f"[s{j}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:duration=longest:normalize=0,alimiter=limit=0.95[a]")
out = D + TAG + "_sfx.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "256k", "-t", f"{T}", "-movflags", "+faststart", out], check=True)
print("OK", out, len(EV), "sfx")
