#!/usr/bin/env python3
"""Row of 2x crops around an effect, one per frame (used by tools/cannon/vfx_review.sh)."""
import sys
from PIL import Image, ImageDraw

pfx, frames, pos, crop, out, full, label = sys.argv[1:8]
frames = frames.split(",")
x, y = [int(v) for v in pos.split()]
c = int(crop)
tile = 240
imgs = [Image.open(f"{pfx}_{f}.png").convert("RGB") for f in frames]
W, H = imgs[0].size
x, y = x * W // 1080, y * W // 1080              # unproject_position is in the 1080-wide base viewport
x0 = min(max(x - c // 2, 0), W - c)
y0 = min(max(y - c * 6 // 10, 0), H - c)          # a little more room above the effect than below
sheet = Image.new("RGB", (tile * len(imgs) + 4 * (len(imgs) - 1), tile + 18), (24, 24, 28))
d = ImageDraw.Draw(sheet)
for i, (im, f) in enumerate(zip(imgs, frames)):
    t = im.crop((x0, y0, x0 + c, y0 + c)).resize((tile, tile), Image.LANCZOS)
    sheet.paste(t, (i * (tile + 4), 18))
    d.text((i * (tile + 4) + 3, 3), f"f{f} ({int(f) / 60:.2f}s)" + (f"  {label}  crop {c}px of 540x960" if i == 0 else ""), fill=(235, 235, 235))
sheet.save(out)
k = frames.index(full) if full in frames else min(1, len(frames) - 1)
imgs[k].save(out[:-4] + "_full.png")
print("saved", out)
