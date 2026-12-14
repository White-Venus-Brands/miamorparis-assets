#!/bin/bash
# usage: make_final.sh MOD RAW.mp3 TAG "HOOK|CARD" MUSIC_START ["ANCHOR LINE"] [ALT_LINE_WAV]
# tighten VO (0.2s gaps, 1.07x), align lines to PL, render with karaoke/punch-ins/progress/hook card/loop, mix music.
set -e
cd /home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts
MOD=$1; RAW=$2; TAG=$3; HOOK=$4; MS=$5; ANCHOR_LINE=$6; ALTW=$7
export MOD ANCHOR_LINE HOOK
python3 seg.py "$RAW" >/dev/null
export ALIGN=/tmp/${TAG}_raw.json
python3 align_gen.py "$RAW" > /tmp/${TAG}_raw.txt
python3 - "$RAW" "$TAG" "$ALTW" <<'EOF'
import json, subprocess, sys
raw, tag, altw = sys.argv[1], sys.argv[2], sys.argv[3]
L = json.load(open(f'/tmp/{tag}_raw.json'))['lines']
fc = []; parts = []; ins = ["-i", raw]
if altw:
    ins += ["-i", altw]
for i, (t, s, e) in enumerate(L):
    s = max(0, s - 0.05); e = e + 0.07
    if i == 0 and altw:
        fc.append(f"[1:a]aresample=44100,aformat=channel_layouts=mono,asetpts=PTS-STARTPTS[a0]")
    else:
        fc.append(f"[0:a]atrim={s:.3f}:{e:.3f},aresample=44100,aformat=channel_layouts=mono,asetpts=PTS-STARTPTS[a{i}]")
    parts.append(f"[a{i}]")
    if i < len(L) - 1:
        fc.append(f"anullsrc=r=44100:cl=mono,atrim=0:0.2[g{i}]"); parts.append(f"[g{i}]")
fc.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1,atempo={__import__("os").environ.get("TEMPO","1.07")}[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "44100", "-ac", "1", f"/tmp/{tag}_tight.wav"], check=True)
EOF
export ALIGN=/tmp/${TAG}_tight.json
python3 seg.py /tmp/${TAG}_tight.wav >/dev/null
python3 align_gen.py /tmp/${TAG}_tight.wav > /tmp/${TAG}_tight.txt
export OUT=/tmp/${TAG}_silent.mp4
python3 vo_gen.py | tail -1
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT)
F=$(python3 -c "print($T-1.7)")
ffmpeg -v error -y -i $OUT -i /tmp/${TAG}_tight.wav -ss $MS -t $T -i ../../assets/music/zephira-lofi-reel.mp3 -filter_complex \
 "[1:a]adelay=300:all=1,volume=1.5,aresample=48000,aformat=channel_layouts=stereo[v];[2:a]volume=0.2,afade=t=in:st=0:d=0.1,afade=t=out:st=$F:d=1.7,aresample=48000[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -t $T -movflags +faststart ${TAG}.mp4
echo "OK ${TAG}.mp4 $T"
