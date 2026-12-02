"""Offline regression checks for the optional static center-access report."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

GENERATOR = Path(__file__).resolve().parents[2] / "tools/gameplay/gen"
sys.path.insert(0, str(GENERATOR))
import access_report as access


def product(uid, product_id, position, counts=True, rotation=None):
    return {"id": uid, "product_id": product_id, "position": position,
            "rotation_degrees": rotation or [0., 0., 0.], "counts_for_goal": counts}


def fixture(uid=9104):
    # Three exact authored positions from seed 140/9104's stock case. The
    # apron in this reduced test is non-counting and remains a physical blocker.
    return {"id": uid, "world": "alpine", "platform": {"radius": 1.08, "top_y": .8},
            "goal": {"type": "remove_count", "required": 2}, "products": [
                product("p01", "ice_pillar", [-.51, 1.11, -.1]),
                product("p02", "juice_carton", [.51, 1.1, -.1]),
                product("p11", "ice_cube", [.23, 1., .55], counts=False),
            ]}


class AccessReportTest(unittest.TestCase):
    def setUp(self):
        self.catalog = access.layout.load_products()
        self.projectile = json.loads((Path(access.layout.REPO) / "data/projectile.json").read_bytes())

    def test_direct_and_optically_visible_intercept(self):
        result = access.report_level(fixture(), self.catalog, self.projectile)
        self.assertEqual(result["counts"], {"target_first_both": 1, "stable_other_product_first": 1})
        direct, intercepted = result["targets"]
        self.assertEqual(direct["continuous"]["first"], {"ms": 193, "hit_ids": ["p01"]})
        self.assertEqual(direct["continuous"], direct["fixed60"])
        self.assertEqual(intercepted["rays"], ["p02"] * 5)
        self.assertEqual(intercepted["word_be"], "3f028f5c3f8ccccdbdcccccd")
        self.assertEqual(intercepted["continuous"], intercepted["fixed60"])
        self.assertEqual(intercepted["continuous"], {"first": {"ms": 145, "hit_ids": ["p11"]}, "target_ms": 193})
        self.assertEqual(intercepted["earlier_product"], {"id": "p11", "eligible": False})

    def test_eligibility_and_unsupported_layout(self):
        board = fixture()
        board["goal"] = {"type": "break_ice", "required": 1}
        result = access.report_level(board, self.catalog, self.projectile)
        self.assertEqual([row["target"] for row in result["targets"]], ["p01"])
        board["products"][-1]["rotation_degrees"] = [0., 45., 0.]
        result = access.report_level(board, self.catalog, self.projectile)
        self.assertEqual(result["status"], "unsupported_layout")
        self.assertEqual(result["eligible"], 1)
        self.assertEqual(result["targets"], [])
        board["products"][-1]["rotation_degrees"] = [0., 0., 0.]
        board["platform"]["radius"] = 1.2
        self.assertEqual(access.report_level(board, self.catalog, self.projectile)["status"], "unsupported_layout")

    def test_short_lead_or_model_disagreement_remains_ambiguous(self):
        model = {"first": {"ms": 100, "hit_ids": ["p02"]}, "target_ms": 107}
        self.assertEqual(access.classify("p01", (model, model)), "ambiguous")
        model["target_ms"] = 108
        self.assertEqual(access.classify("p01", (model, model)), "stable_other_product_first")
        different = {"first": {"ms": 100, "hit_ids": ["p11"]}, "target_ms": 108}
        self.assertEqual(access.classify("p01", (model, different)), "ambiguous")

    def test_cli_reads_final_fixture_bytes_without_mutation(self):
        with tempfile.TemporaryDirectory() as output:
            directory = Path(output)
            documents = {
                "generation.json": {"seed": 140, "grammar": "spread", "levels": [{"id": 9104}, {"id": 9105}]},
                "level_9104.json": fixture(),
                "level_9105.json": fixture(9105),
            }
            for name, value in documents.items():
                (directory / name).write_text(json.dumps(value) + "\n")
            before = {path.name: path.read_bytes() for path in directory.iterdir()}
            cmd = [sys.executable, "-B", str(GENERATOR / "access_report.py"), output, "--level", "9104"]
            report = json.loads(subprocess.check_output(cmd))
            self.assertEqual(report["generation_sha256"], hashlib.sha256(before["generation.json"]).hexdigest())
            self.assertEqual(len(report["levels"]), 1)
            self.assertEqual(report["levels"][0]["id"], 9104)
            self.assertEqual(report["levels"][0]["fixture_sha256"], hashlib.sha256(before["level_9104.json"]).hexdigest())
            self.assertEqual({path.name: path.read_bytes() for path in directory.iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
