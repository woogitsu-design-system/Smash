"""Glue a frame sequence (tools/environment/seq_shot.gd) into one contact sheet.
python3 tools/environment/contact_sheet.py <out.png> <label> <dt seconds> [--crop x0,y0,x1,y1[@zoom]]... [--diff] <frame0.png> <frame1.png> ...
Row 1: the full frames. One more row per --crop: that region of every frame, enlarged (small motion such as a swaying
lantern is only 1-10 px on a 540x960 frame). --diff adds a last row: |frame i - frame 0| x4, i.e. everything that moved."""
import sys
from PIL import Image, ImageDraw, ImageChops


def main():
    a = sys.argv[1:]
    out, label, dt = a[0], a[1], float(a[2])
    crops, files, diff = [], [], False
    i = 3
    while i < len(a):
        if a[i] == '--crop':
            spec = a[i + 1]; zoom = 3.0
            if '@' in spec:
                spec, z = spec.split('@'); zoom = float(z)
            crops.append((tuple(int(v) for v in spec.split(',')), zoom)); i += 2
        elif a[i] == '--diff':
            diff = True; i += 1
        else:
            files.append(a[i]); i += 1
    fr = [Image.open(f).convert('RGB') for f in files]
    n = len(fr)
    tw = 270
    th = int(fr[0].height * tw / fr[0].width)
    rows = [[f.resize((tw, th), Image.LANCZOS) for f in fr]]
    for (box, zoom) in crops:
        rows.append([f.crop(box).resize((int((box[2] - box[0]) * zoom), int((box[3] - box[1]) * zoom)), Image.LANCZOS) for f in fr])
    if diff:
        rows.append([ImageChops.difference(f, fr[0]).point(lambda v: min(255, v * 4)).resize((tw, th), Image.LANCZOS) for f in fr])
    pad = 6
    cw = max(r[0].width for r in rows)
    W = pad + n * (cw + pad)
    H = 26 + sum(r[0].height + pad + 14 for r in rows)
    sheet = Image.new('RGB', (W, H), (24, 28, 36))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 6), '%s   (%d frames, %.2g s apart)' % (label, n, dt), fill=(255, 255, 255))
    y = 26
    names = ['frame'] + ['crop %d,%d-%d,%d x%g' % (b + (z,)) for (b, z) in crops] + (['|frame - frame 0| x4'] if diff else [])
    for r, nm in zip(rows, names):
        for k, im in enumerate(r):
            x = pad + k * (cw + pad)
            sheet.paste(im, (x, y + 14))
            d.text((x, y), '%s  t=%.3gs' % (nm, k * dt), fill=(190, 200, 215))
        y += r[0].height + pad + 14
    sheet.save(out)
    print('saved', out, sheet.size)


main()
