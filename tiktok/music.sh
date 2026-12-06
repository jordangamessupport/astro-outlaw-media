#!/bin/sh
# music.sh VIDEO.mp4 MUSIC.ogg OUT.mp4 [START_SECONDS]
# Replaces the video's game audio (which jumps at every cut) with one continuous music track from the game's own
# soundtrack, starting START seconds into the track: a short fade in, a 1.5 s fade out at the end, loudness evened
# for TikTok (-14 LUFS, true peak -1.5 dB). Jordan (Dec 6): the music cutting with the video sounded bad.
V="$1"; M="$2"; O="$3"; S="${4:-0}"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
ST=$(python3 -c "print(max(0, $D - 1.5))")
ffmpeg -v error -y -i "$V" -ss "$S" -i "$M" -map 0:v -map 1:a -t "$D" \
  -af "afade=t=in:st=0:d=0.3,afade=t=out:st=$ST:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O"
