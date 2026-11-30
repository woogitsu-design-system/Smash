"""Run inside the disposable project made by verify_atlas_pages.sh."""
import sys
from pathlib import Path

if (Path(__file__).resolve().parents[2] / ".git").exists():
    sys.exit("Run verify_atlas_pages.sh to generate the fixture in a disposable copy")

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/products"))
import gen_products as gen
from paint import Sheet

pid = "overflow_fixture"
entry = dict(gen.BY_ID["pretzel_box"], id=pid, visual_scene=f"res://scenes/products/visual/{pid}.tscn",
             debris_scene=f"res://scenes/products/debris/{pid}_debris.tscn")
gen.CATALOG.append(entry)
gen.BY_ID[pid] = entry


def paint_fixture():
    # Larger than every residual strip in the released atlas.
    gen.ATLAS.add(Sheet(pid, 700, 350, "#00ff00"))


def build_fixture():
    product = gen.PRODUCTS["pretzel_box"]()
    meshes = [product["intact"], product["damaged"]] + [m for _, m, _ in product["debris"]]
    for mesh in meshes:
        mesh.sheet[mesh.sheet == "pretzel_box"] = pid
    return product


gen.EXTRA_PAINTERS.append(paint_fixture)
gen.PRODUCTS[pid] = build_fixture
gen.main()
