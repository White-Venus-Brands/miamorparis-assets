#!/bin/bash
# remix.sh TAG MUSIC_START
cd /home/claude/miamorparis-assets/posts/2026-12-12-perfume-facts
TAG=$1; MS=$2; OUT=/tmp/${TAG}_silent.mp4
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT); F=$(python3 -c "print($T-1.7)")
ffmpeg -v error -y -i $OUT -i /tmp/${TAG}_tight.wav -ss $MS -t $T -i ../../assets/music/zephira-lofi-reel.mp3 -filter_complex \
 "[1:a]adelay=300:all=1,volume=1.5,aresample=48000,aformat=channel_layouts=stereo[v];[2:a]volume=0.2,afade=t=in:st=0:d=0.1,afade=t=out:st=$F:d=1.7,aresample=48000[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -t $T -movflags +faststart ${TAG}.mp4
ffmpeg -i ${TAG}.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_vol|max_vol" | tr '\n' ' '; echo
