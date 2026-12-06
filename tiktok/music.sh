#!/bin/sh
# music.sh VIDEO.mp4 MUSIC.ogg OUT.mp4 [START_SECONDS] [MUSIC_LEVEL]
# One continuous track from the game's soundtrack under the whole post, so nothing jumps at the cuts, mixed with
# the video's own sound effects (Capture Studio records with the music silent since v197). The track starts START
# seconds in, at MUSIC_LEVEL (default 0.55) against the effects; a short fade in, a 1.5 s fade out at the end,
# loudness evened for TikTok (-14 LUFS, true peak -1.5 dB). A video with no sound gets the music alone.
V="$1"; M="$2"; O="$3"; S="${4:-0}"; L="${5:-0.55}"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
ST=$(python3 -c "print(max(0, $D - 1.5))")
if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$V" | grep -q .; then
  F="[1:a]atrim=0:$D,afade=t=in:st=0:d=0.3,volume=$L[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,afade=t=out:st=$ST:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
else
  F="[1:a]atrim=0:$D,afade=t=in:st=0:d=0.3,afade=t=out:st=$ST:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
fi
ffmpeg -v error -y -i "$V" -ss "$S" -i "$M" -filter_complex "$F" -map 0:v -map "[a]" -t "$D" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O"
