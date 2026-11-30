#!/usr/bin/env bash
# Contact sheet of level start poses: renders every level through tools/gameplay/render_level.sh
# (real Mobile-renderer frames) and tiles them with PIL.
# usage: tools/gameplay/contact_sheet.sh <first> <last> <out.png> [cols=5] [WxH=405x720] [tile_width=270]
#   env: SS_BOX=<sandbox name> (default gp_render), KEEP=<dir> keeps the single frames there
set -euo pipefail
cd "$(dirname "$0")/../.."
FIRST="$1"; LAST="$2"; OUT="$(realpath -m "$3")"; COLS="${4:-5}"; RES="${5:-405x720}"; TILE="${6:-270}"
DIR="${KEEP:-$(mktemp -d /tmp/ss_sheet.XXXXXX)}"; mkdir -p "$DIR"
export SS_BOX="${SS_BOX:-gp_render}"
for id in $(seq "$FIRST" "$LAST"); do
  [[ -f "data/levels/level_$(printf %02d "$id").json" ]] || continue
  tools/gameplay/render_level.sh "$id" "$DIR/level_$(printf %02d "$id").png" "$RES" idle >/dev/null
done
python3 - "$DIR" "$OUT" "$COLS" "$TILE" "$FIRST" "$LAST" <<'PY'
import sys
from pathlib import Path
from PIL import Image
src, out, cols, tile = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
first, last = map(int, sys.argv[5:7])
files = [Path(src) / f"level_{level:02d}.png" for level in range(first, last + 1)
         if Path(f"data/levels/level_{level:02d}.json").is_file()]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size
th = round(h * tile / w)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tile, rows * th), "white")
for i, im in enumerate(ims):
    sheet.paste(im.resize((tile, th), Image.LANCZOS), ((i % cols) * tile, (i // cols) * th))
sheet.save(out)
print("saved %s (%d levels)" % (out, len(ims)))
PY
