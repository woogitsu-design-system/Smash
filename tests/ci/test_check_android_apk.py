"""Check the campaign package verifier against small, synthetic APKs."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve().parents[2] / "tools/ci/check_android_apk.py"
INDEX = "data/levels/index.json"
LEVEL = "data/levels/level_02.json"
WORLDS = "data/worlds.json"


class AndroidApkTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.repo = root / "checkout"
        self.apk = root / "SnackSmash.apk"
        rows = [{"id": level, "file": f"level_{level:02d}.json", "world": "boardwalk"}
                for level in (1, 2)]
        sources = {
            INDEX: {"schema_version": 1, "lab_id_min": 9000, "level_count": 2, "levels": rows},
            WORLDS: {"schema_version": 2, "worlds": [{"id": "boardwalk", "levels": [1, 2]}]},
        }
        for row in rows:
            sources[f"data/levels/{row['file']}"] = {"id": row["id"], "world": row["world"]}
        self.members = {"assets/assets/ui/icon.png": b"unrelated resource"}
        for name, document in sources.items():
            raw = (json.dumps(document) + "\n").encode()
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            self.members[f"assets/{name}"] = raw

    def write_apk(self, members):
        with ZipFile(self.apk, "w") as archive:
            for name, body in members.items():
                archive.writestr(name, body)

    def verify(self, expected_exit):
        process = subprocess.run([sys.executable, str(SCRIPT), str(self.apk), "--repo", str(self.repo)],
                                 capture_output=True, text=True, timeout=10)
        self.assertEqual(process.returncode, expected_exit, process.stdout + process.stderr)
        return process

    def assert_invalid(self, member):
        result = self.verify(1)
        self.assertIn("APK verification failed:", result.stderr)
        self.assertIn(member, result.stderr)

    def test_matching_package_passes(self):
        self.write_apk(self.members)
        self.assertIn("Verified 2 campaign levels", self.verify(0).stdout)

    def test_stale_campaign_bytes_are_rejected(self):
        for name in (INDEX, LEVEL, WORLDS):
            with self.subTest(name=name):
                member = f"assets/{name}"
                # Identical decoded JSON still needs to match the checkout byte for byte.
                self.write_apk({**self.members, member: self.members[member] + b"\n"})
                self.assert_invalid(name)

    def test_missing_indexed_level_is_rejected(self):
        members = dict(self.members)
        del members[f"assets/{LEVEL}"]
        self.write_apk(members)
        self.assert_invalid(LEVEL)

    def test_unindexed_and_excluded_members_are_rejected(self):
        for member in ("assets/data/levels/level_03.json", "assets/data/levels/level_9103.json",
                       "assets/data/level_9103.json", "assets/tests/gameplay/levels/level_9103.json"):
            with self.subTest(member=member):
                self.write_apk({**self.members, member: b'{"id": 9103}\n'})
                self.assert_invalid(member)

    def test_corrupt_zip_member_is_rejected(self):
        self.write_apk(self.members)
        # Damage a stored entry without updating its CRC or moving the ZIP directory.
        raw = self.apk.read_bytes()
        changed = raw.replace(b"unrelated resource", b"Unrelated resource", 1)
        self.assertNotEqual(changed, raw)
        self.apk.write_bytes(changed)
        self.assert_invalid("assets/assets/ui/icon.png")


if __name__ == "__main__":
    unittest.main()
