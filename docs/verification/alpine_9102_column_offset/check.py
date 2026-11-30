"""Rebuild and verify the archived 9102 column variants without Godot."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, indent=1, ensure_ascii=False) + "\n").encode()


def verify(archive, repo):
    plan = json.loads((archive / "plan.json").read_bytes())
    for name, digest in plan["source_sha256"].items():
        require(sha256((repo / name).read_bytes()).hexdigest() == digest, f"Pinned source changed: {name}")
    raw = (repo / plan["original_fixture"]).read_bytes()
    sys.dont_write_bytecode = True
    gen = repo / "tools/gameplay/gen"
    sys.path.insert(0, str(gen))
    import alpine_lab as lab

    layout, catalog = lab.layout, lab.layout.load_products()
    original = next(row for row in runpy.run_path(str(gen / "chapter_03.py"))["LEVELS"] if row["id"] == 9102)
    stock = json.loads(raw)
    for case in plan["cases"]:
        spec, expected = deepcopy(original), deepcopy(stock)
        z = case["z_m"]
        if case["label"] != "neutral":
            tokens = []
            for layer in spec["layers"]:
                tokens.append(layer.split())
            ordered = ((layer, index) for layer in tokens for index in range(len(layer)))
            for number, (layer, index) in enumerate(ordered, 1):
                if f"p{number:02d}" in plan["moved_ids"]:
                    require(layer[index].endswith(",-0.10"), "Unexpected original Z token")
                    layer[index] = layer[index].removesuffix(",-0.10") + "," + z
            spec["layers"] = [" ".join(layer) for layer in tokens]
            for item in expected["products"]:
                if item["id"] in plan["moved_ids"]:
                    item["position"][2] = float(z)
        items = layout.build_layout(spec["layers"], catalog)
        require(not layout.validate_spec(spec, items, catalog)
                and {item.item_id: item.supports for item in items} == plan["supports"], "Full support record differs")
        gate, assessed, targets, visibility = lab.assess_layout(deepcopy(spec), catalog)
        require(gate == 0 and assessed == items and sorted(targets) == case["counting_targets"]
                and visibility == case["initial_visibility"], "G1 or G2 differs")
        rebuilt = encode(layout.to_level_json(spec, items, catalog))
        saved = raw if case["label"] == "neutral" else (archive / case["fixture"]).read_bytes()
        require(rebuilt == encode(expected) == saved and sha256(saved).hexdigest() == case["fixture_sha256"],
                f"Variant bytes or unintended fields differ: {case['label']}")
        print(f"{case['label']}: exact fixture, supports and G1/G2 verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    options = parser.parse_args()
    verify(Path(__file__).resolve().parent, options.repo.resolve())
