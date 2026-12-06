#!/bin/sh
# finish.sh VIDEO.mp4 OUT.mp4
# Astro Outlaw posts keep the game's own sound (its soundtrack and effects, recorded by Capture Studio);
# this just evens the loudness for TikTok (-14 LUFS, true peak -1.5 dB) and fades the last second.
V="$1"; O="$2"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
ST=$(python3 -c "print(max(0, $D - 1.0))")
ffmpeg -v error -y -i "$V" -af "afade=t=out:st=$ST:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O"
