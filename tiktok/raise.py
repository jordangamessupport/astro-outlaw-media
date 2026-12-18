"""Rebuilds a finished compose.py post with the game smaller and raised, so the ship stays above TikTok's caption.

compose.py puts the game at 844 x 1500 from y 420 to the bottom edge, where TikTok's caption and buttons cover
the ship. This cuts the band (top 420 px) and the game back out of the finished post and lays them out again:
band unchanged, game scaled to GAME_H tall and centred, the strip under it filled with the band's navy.

  python3 raise.py IN.mp4 OUT.mp4 [--game-h 1200]
"""
import argparse, subprocess

W, H, BAND = 1080, 1920, 420
GX, GW, GH = 118, 844, 1500          # where compose.py put the game
BG = "0x0D0B1C"                      # the game's deep space navy (13, 11, 28)

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--game-h", type=int, default=1200)
a = ap.parse_args()
gh = a.game_h - a.game_h % 2
gw = round(gh * GW / GH / 2) * 2
x = (W - gw) // 2
fc = (f"[0:v]split[a][b];[a]crop={W}:{BAND}:0:0[band];[b]crop={GW}:{GH}:{GX}:{BAND},scale={gw}:{gh}:flags=lanczos[game];"
      f"color=c={BG}:s={W}x{H}:r=30[bg];[bg][band]overlay=0:0:shortest=1[t];[t][game]overlay={x}:{BAND}:shortest=1,format=yuv420p[v]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.inp, "-filter_complex", fc, "-map", "[v]", "-map", "0:a?",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "copy", "-movflags", "+faststart", a.out],
               check=True)
print(a.out, f"game {gw}x{gh} at x {x}, y {BAND}..{BAND + gh}")
