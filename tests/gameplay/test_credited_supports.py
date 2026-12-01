"""CLI regressions for the fixture-bound credited support report."""

import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/verification/credited_supports.py"
sys.path.insert(0, str(ROOT / "tools/gameplay"))
import layout_tool as layout  # noqa: E402


class CreditedSupportsTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        folder = Path(scratch.name)
        self.recipe = folder / "chapter.py"
        self.fixture = folder / "fixture.json"
        self.trace_file = folder / "trace.json"
        self.proof_file = folder / "proof.json"
        recipe = {
            "id": 9100, "world": "alpine", "title": "Support grouping control",
            "layers": ["jam_red@-0.55,0 jam_red@0.55,0", "jam_orange@-0.55,0"],
            "goal": {"type": "remove_count", "required": 2},
            "shots": 5, "stars": (3, 4),
        }
        self.recipe.write_text(f"LEVELS = {[recipe]!r}\n", encoding="utf-8")
        catalog = layout.load_products()
        fixture = layout.to_level_json(recipe, layout.build_layout(recipe["layers"], catalog), catalog)
        fixture_hash = self.write_json(self.fixture, fixture)
        target = [0.125, 1.0, -0.125]
        self.proof = {"level": 9100, "fixture_sha256": fixture_hash, "shots": [target],
                      "aim_f32_le_xyz": struct.pack("<fff", *target).hex()}
        self.trace = {
            "level": 9100, "status": "complete", "errors": [], "fixture_sha256": fixture_hash,
            "aim_m": target, "aim_f32_le_xyz": self.proof["aim_f32_le_xyz"],
            "shot_callbacks": 1, "contact_callbacks": 1,
            "roster": {row["id"]: {"counted": True, "protected": False, "product_id": row["product_id"]}
                       for row in fixture["products"]},
            "events": [
                {"kind": "shot_fired", "shots_used": 1, "physics_frame": 20, "projectile_id": "sphere"},
                {"kind": "first_contact", "physics_frame": 29, "projectile_id": "sphere",
                 "collider": {"kind": "product", "resolved": True, "item_id": "p02", "product_id": "jam_red"}},
                {"kind": "item_removed", "item_id": "p01", "physics_frame": 45},
                {"kind": "item_removed", "item_id": "p03", "physics_frame": 46},
            ],
            "terminal": {"load_ok": True, "flow_state": "READY", "queued_aims_fired": 1, "shots_used": 1,
                         "effective_counted_ids": ["p01", "p02", "p03"], "removed": 2,
                         "item_removed_signal_ids": ["p01", "p03"], "gone_ids": ["p01", "p03"],
                         "removed_ids": ["p01", "p03"]},
        }

    @staticmethod
    def write_json(path, data):
        raw = (json.dumps(data) + "\n").encode()
        path.write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def invoke(self, *python_flags):
        self.trace["proof_sha256"] = self.write_json(self.proof_file, self.proof)
        self.write_json(self.trace_file, self.trace)
        return subprocess.run(
            [sys.executable, "-B", *python_flags, str(SCRIPT), "--fixture", str(self.fixture),
             "--recipe", str(self.recipe), "--trace", str(self.trace_file), "--proof", str(self.proof_file)],
            capture_output=True, text=True,
        )

    def test_groups_credits_by_authored_support_and_records_resolved_contact(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["credited_support_groups"], {"p01": ["p01", "p03"]})
        self.assertEqual(report["credited_authored_z_m"], [0.0])
        self.assertEqual(report["first_contact_status"], "reported_product")
        self.assertEqual(report["first_contact"], {"item_id": "p02", "physics_frame": 29, "component": "p02",
                                                   "credited": False, "credited_outside_component": 2})

    def test_world_contact_retains_credits_without_inferring_a_product(self):
        self.trace["events"][1]["collider"] = {"kind": "world", "resolved": True}
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["credited_support_groups"], {"p01": ["p01", "p03"]})
        self.assertEqual(report["first_contact_status"], "unresolved")
        self.assertIsNone(report["first_contact"])

    def test_conflicting_receipt_count_errors_even_with_assertions_disabled(self):
        self.trace["terminal"]["removed"] = 3
        result = self.invoke("-O")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("terminal count disagree", result.stderr)

    def test_trace_and_proof_must_use_the_same_exact_aim(self):
        self.trace["aim_m"] = [0.25, 1.0, -0.125]
        result = self.invoke()
        self.assertEqual(result.returncode, 2)
        self.assertIn("aim coordinates disagree", result.stderr)

    def test_decimal_aim_spellings_can_round_to_the_same_words(self):
        self.proof["shots"] = [[0.100000001490116, 1.0, -0.125]]
        self.proof["aim_f32_le_xyz"] = "cdcccc3d0000803f000000be"
        self.trace["aim_m"] = [0.10000000149011612, 1.0, -0.125]
        self.trace["aim_f32_le_xyz"] = self.proof["aim_f32_le_xyz"]
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["aim_f32_le_xyz"], self.proof["aim_f32_le_xyz"])

    def test_duplicate_contacts_must_belong_to_the_opening_projectile(self):
        first = self.trace["events"][1]
        duplicate = {**first, "physics_frame": 30}
        self.trace["events"].insert(2, duplicate)
        self.trace["contact_callbacks"] = 2
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["first_contact_status"], "ambiguous")
        self.assertIsNone(json.loads(result.stdout)["first_contact"])

        duplicate["projectile_id"] = "other"
        result = self.invoke()
        self.assertEqual(result.returncode, 2)
        self.assertIn("does not belong to the opening projectile", result.stderr)

        duplicate.update(projectile_id="sphere", physics_frame=19)
        result = self.invoke()
        self.assertEqual(result.returncode, 2)
        self.assertIn("does not belong to the opening projectile", result.stderr)

    def test_fixture_bytes_must_match_both_receipts(self):
        self.fixture.write_bytes(self.fixture.read_bytes() + b" ")
        result = self.invoke()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Fixture bytes do not match", result.stderr)


if __name__ == "__main__":
    unittest.main()
