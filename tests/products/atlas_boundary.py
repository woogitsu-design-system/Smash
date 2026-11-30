"""Small exact-fit and atomic spill cases using the same padded pixel math as production."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/products"))
from paint import Atlas, ProductPages, Sheet

atlas = Atlas(size=16, gutter=1)
# 16 logical pixels become 14 painted pixels + one gutter on each side.
old = atlas.add(Sheet("old", 16, 16))
sheets = {s.name: s for s in [old, Sheet("full", 16, 16), Sheet("half", 7, 7),
                               Sheet("other", 7, 7), Sheet("oversize", 18, 18)]}
pages = ProductPages(atlas, atlas.pack(), sheets)
assert pages.assign(["old"]) == 0 and len(pages.images) == 1
assert pages.assign(["full"]) == 1 and pages.rects[1]["full"] == (1/16, 1/16, 14/16, 14/16)
assert pages.assign(["half"]) == 2
assert pages.assign(["other", "half"]) == 2
assert pages.assign(["full"]) == 1
assert pages.assign(["old"]) == 0
before = pages.cursor, len(pages.images), dict(pages.rects[-1])
try:
    pages.assign(["half", "oversize"])
except ValueError:
    assert before == (pages.cursor, len(pages.images), pages.rects[-1])
else:
    raise AssertionError("An oversized product should fail without altering its page")
print("PASS atlas boundaries, shared sheets and atomic spill")
