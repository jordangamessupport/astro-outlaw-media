"""Builds a 1080x1920 TikTok post from Astro Outlaw Capture Studio recordings (1080x1920 portrait gameplay).

The caption sits in its own 420 px band above the game, so it never covers anything in the game. The game is
scaled to fit TikTok's safe area under the band (844 x 1500).

  python3 compose.py OUT.mp4 --caption "text" [--style meme|space] [--mute] CLIP[:start:end] [CLIP[:start:end] ...]

  --style meme   white band, black bold text (the classic meme layout)
  --style space  dark space band, white text in the game's font (Jersey 10; default)
  --style gold   dark space band, the game's gold text (for highlights: evolutions, wins)
  --mute         drop the game audio, for posts that get a TikTok sound added before publishing
  --labels "A|B|..."  a label over each clip, in order (e.g. "Level 1|Level 2|Level 3"): gold, in the game's
                 font, just under the game's score; an empty entry leaves that clip unlabelled
Clips longer than the cut are trimmed; several clips are joined in order.
"""
import argparse, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, BAND = 1080, 1920, 420
HERE = os.path.dirname(os.path.abspath(__file__))
PIXEL = os.path.join(HERE, "fonts", "Jersey10-Regular.ttf")      # the game's font (SIL OFL)
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(BOLD): BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
BG = (13, 11, 28)   # the game's deep space navy
# style: (band colour, text colour, font, starting size)
STYLES = {"meme": ((255, 255, 255), (12, 12, 12), BOLD, 72), "space": (BG, (255, 255, 255), PIXEL, 120),
          "gold": (BG, (255, 209, 89), PIXEL, 120)}

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-3000:])

# On tall phones (iPhone ~19.5:9) TikTok zooms the 9:16 video to fill the screen and trims ~100 px off each
# side, so the game and the caption stay inside the middle SAFE_W pixels.
SAFE_W = 880
# TikTok draws its top bar (status bar, search box, the phone's camera cutout) over roughly the top 230 px,
# so the caption sits in the lower part of the band, from SAFE_TOP down to the game.
SAFE_TOP = 235

def balance(words, n, font, d):
    """Split words into n lines whose widest line is as narrow as possible (so no word sits alone on the last line)."""
    if n <= 1 or len(words) <= n: return [" ".join(words)] if n <= 1 else words
    best, best_w = None, 1e9
    def rec(start, k, acc):
        nonlocal best, best_w
        if k == 1:
            ls = acc + [" ".join(words[start:])]
            w = max(d.textlength(l, font=font) for l in ls)
            if w < best_w: best, best_w = ls, w
            return
        for end in range(start + 1, len(words) - k + 2):
            rec(end, k - 1, acc + [" ".join(words[start:end])])
    rec(0, n, [])
    return best

def band_png(text, style, path):
    bg, fg, face, size = STYLES[style]
    im = Image.new("RGB", (W, BAND), bg); d = ImageDraw.Draw(im)
    room = BAND - SAFE_TOP - 18
    while True:   # largest size where the wrapped text fits the safe part of the band
        font = ImageFont.truetype(face, size)
        lines, line = [], ""
        for w in text.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=font) <= SAFE_W - 40: line = t
            else: lines.append(line); line = w
        lines.append(line)
        lines = balance(text.split(), len(lines), font, d)   # even lines, no word left on its own
        lh = int(size * (0.92 if face == PIXEL else 1.15))
        if lh * len(lines) <= room or size <= 40: break
        size -= 2
    y = SAFE_TOP + (room - lh * len(lines)) // 2
    for ln in lines:
        d.text(((W - d.textlength(ln, font=font)) / 2, y), ln, font=font, fill=fg); y += lh
    im.save(path)

def label_png(text, path):
    """A label for one clip: gold Jersey 10 with a dark outline, on a transparent 1080 x 1500 layer."""
    im = Image.new("RGBA", (W, H - BAND), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    font = ImageFont.truetype(PIXEL, 110)
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, 150), text, font=font, fill=(255, 209, 89), stroke_width=7, stroke_fill=(13, 11, 28))
    im.save(path)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("clips", nargs="+")
    ap.add_argument("--caption", required=True); ap.add_argument("--style", default="space", choices=STYLES)
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--labels", default="")
    a = ap.parse_args()
    labels = a.labels.split("|") if a.labels else []
    tmp = tempfile.mkdtemp()
    parts = []
    for i, spec in enumerate(a.clips):
        path, *rng = spec.split(":")
        p = os.path.join(tmp, f"p{i}.mp4")
        cut = (["-ss", rng[0]] if rng and rng[0] else []) + (["-to", rng[1]] if len(rng) > 1 and rng[1] else [])
        lab = labels[i].strip() if i < len(labels) else ""
        extra, chain = [], ""
        if lab:
            lp = os.path.join(tmp, f"l{i}.png"); label_png(lab, lp)
            extra = ["-i", lp]; chain = ";[g][2:v]overlay=0:0[v]"
        run(["ffmpeg", "-v", "error", "-y", *cut, "-i", path, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", *extra,
             "-filter_complex", f"[0:v]fps=30,scale={SAFE_W}:{H - BAND}:force_original_aspect_ratio=decrease,"
             f"pad={W}:{H - BAND}:(ow-iw)/2:0:color=0x0d0b1c,setsar=1" + ("[g]" + chain if lab else "[v]"),
             "-map", "[v]", "-map", "0:a?" if not a.mute else "1:a", "-shortest",
             "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", p])
        parts.append(p)
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    body = os.path.join(tmp, "body.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body])
    png = os.path.join(tmp, "band.png"); band_png(a.caption, a.style, png)
    run(["ffmpeg", "-v", "error", "-y", "-i", body, "-i", png, "-filter_complex",
         f"[0:v]pad={W}:{H}:0:{BAND}:color=black[b];[b][1:v]overlay=0:0,format=yuv420p[v]",
         "-map", "[v]", "-map", "0:a?", "-r", "30", "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-preset", "slow",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out])
    print("wrote", a.out)

if __name__ == "__main__":
    main()
