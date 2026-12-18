# astro-outlaw-media

Finished TikTok posts for **Astro Outlaw** (@astro.outlaw). Buffer downloads each video from its
raw.githubusercontent.com link, so this repo is public and keeps only finished posts (no raw captures).

## Tools (`tiktok/`)
- `compose.py` builds a 1080 x 1920 post from Capture Studio recordings (1080 x 1920 gameplay): a caption band
  on top (in the game's font, Jersey 10), the game scaled into TikTok's safe area below.
  `python3 compose.py OUT.mp4 --caption "text" [--style space|gold|meme] CLIP[:start:end] [CLIP ...]`
- `finish.sh VIDEO OUT` evens the loudness for TikTok (-14 LUFS) and fades the last second. The posts keep the
  game's own sound (its soundtrack and effects).
- `fonts/` Jersey 10 (SIL Open Font License, see OFL_jersey10.txt).

## Layout rules (from Solar System Solitaire, Dec 2026)
On tall iPhones TikTok zooms the 9:16 video to fill the screen (about 100 px trimmed off each side) and its top
bar covers roughly the top 230 px. Captions sit between y 235 and 402 and within 840 px; the game fits 880 x 1500.
