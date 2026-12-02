"""Public CLI regression tests for the offline solver-depth report."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[2] / "tools/verification/solver_depth.py"
LEVEL = 9103


class SolverDepthTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.archive = Path(temporary.name)
        self.slot = self.archive / str(LEVEL)
        self.slot.mkdir()
        self.record = dict(id=LEVEL, profile=[2, 4, 6, 7], required=7,
                           removed_on_replay=[3, 7], three_star_replay=True, failed_filter=None)
        self.fixture = dict(id=LEVEL, goal={"required": 7}, stars={"three_star_max_shots": 6})
        self.proof = dict(level=LEVEL, solved=True, stars=3, required=7, removed=7,
                          shots_used=2, three_star_max_shots=6,
                          shots=[[0, 1, 0], [0.1, 1.2, 0]], hash="0123456789abcdef")
        self.write(self.archive / "generation.json", dict(seed=105, grammar="spread",
                   levels=[dict(id=9109, target=7), dict(id=LEVEL, target=5)]))
        self.write(self.archive / "run.json", dict(engine="4.6.stable.official.89cea1439",
                                                    fingerprint="a" * 64))
        for directory in (self.archive, self.slot):
            self.write(directory / f"level_{LEVEL}.json", self.fixture)
        self.write(self.slot / f"solution_{LEVEL}.json", self.proof)
        self.replay({"won": True, "removed": [3, 7]})

    def write(self, path, data):
        path.write_text(json.dumps(data) + "\n", encoding="utf-8")

    def replay(self, payload):
        (self.slot / "replay.log").write_text("REPLAY " + json.dumps(payload) + "\n", encoding="utf-8")

    def report(self, *arguments):
        self.write(self.slot / "result.json", self.record)
        self.write(self.archive / "benchmark.json",
                   dict(seed=105, grammar="spread", levels=[self.record], validated=1,
                        passed=int(self.record.get("failed_filter") is None), errors=0))
        process = subprocess.run([sys.executable, str(SCRIPT), str(self.archive), *arguments],
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        report = json.loads(process.stdout)
        self.assertEqual(report["measured"], 1)
        return report

    def test_route_can_win_before_the_profile_window(self):
        report = self.report()
        row, = report["levels"]
        self.assertEqual((row["id"], row["target"], row["window"]), (LEVEL, 5, [4, 6]))
        self.assertEqual((row["profile_depth"], row["replay_depth"]), (4, 2))
        self.assertEqual(report["classifications"], {"below": 1, "within": 0, "above": 0})

    def test_nonmonotone_accepted_stock_profile_keeps_verified_replay_separate(self):
        self.record["profile"] = [2, 4, 3, 7, 8]
        row, = self.report()["levels"]
        self.assertEqual(row["profile_depth"], 4)
        self.assertIsNone(row["profile_unavailable"])
        self.assertEqual((row["replay_depth"], row["classification"]), (2, "below"))

    def test_treatment_metadata_is_scoped_to_the_measured_level(self):
        path = self.archive / "generation.json"
        generation = json.loads(path.read_text(encoding="utf-8"))
        baseline, = self.report()["levels"]
        self.assertNotIn("treatments", baseline)
        generation["cap_shots"] = dict(id=9109, original=12, shots=9)
        self.write(path, generation)
        self.assertEqual(self.report()["levels"], [baseline])

        generation["cap_shots"]["id"] = LEVEL
        for accepted in (True, False):
            with self.subTest(accepted=accepted):
                shift = dict(id=LEVEL, item="p10", offset_tenths_mm=1000, accepted=accepted)
                generation["shift_target_x"] = shift
                self.write(path, generation)
                row, = self.report()["levels"]
                self.assertEqual(row.pop("treatments"), dict(shift_target_x=shift,
                                                            cap_shots=generation["cap_shots"]))
                self.assertEqual(row, baseline)

    def test_existing_treatment_arms_keep_their_labels(self):
        path = self.archive / "generation.json"
        generation = json.loads(path.read_text(encoding="utf-8"))
        for arm in ("ground_target", "relocate_target"):
            with self.subTest(arm=arm):
                treatment = dict(id=LEVEL, accepted=True)
                self.write(path, dict(generation, **{arm: treatment}))
                row, = self.report()["levels"]
                self.assertEqual(row["arm"], arm)
                self.assertEqual(row["treatments"], {arm: treatment})

    def test_missing_profile_does_not_erase_verified_route(self):
        del self.record["profile"]
        row, = self.report()["levels"]
        self.assertIsNone(row.get("profile_depth"))
        self.assertEqual((row["replay_depth"], row["classification"]), (2, "below"))

    def test_gate_six_has_no_verified_route(self):
        self.record = dict(id=LEVEL, failed_filter=6, profile=[3, 7])
        self.assertEqual(self.report()["unavailable"], 1)

    def record_profile_rejection(self, gate, counts, *, target=7, objects=12, supply=11, draft=9):
        self.record = dict(id=LEVEL, failed_filter=gate, profile=counts, long_settle_passed=True)
        self.write(self.archive / "generation.json", dict(seed=105, grammar="spread",
                                                         levels=[dict(id=LEVEL, target=target)]))
        raw_fixture = dict(self.fixture, goal={"required": draft}, products=[{} for _ in range(objects)])
        self.write(self.archive / f"level_{LEVEL}.json", raw_fixture)
        (self.slot / f"level_{LEVEL}.json").unlink(missing_ok=True)
        (self.slot / f"solution_{LEVEL}.json").unlink(missing_ok=True)
        (self.slot / "replay.log").unlink(missing_ok=True)
        profile = (f"PROFILE L{LEVEL} objects={objects} counting={supply} required={draft} "
                   f"stars=6/9  removed-after-shot={json.dumps(counts)}  (120 sims, 18s)  (0.25,1.00,-0.25)")
        path = self.slot / "profile.log"
        path.write_text(f"Godot Engine v4.6.stable.official.89cea1439 - https://godotengine.org\n\n{profile}\n")
        return path, profile

    def test_stock_profile_explains_f6_without_inventing_a_route(self):
        self.record_profile_rejection(6, [4, 6, 8, 11])
        baseline = self.report()
        measured = self.report("--stock-profile")
        row, = measured["levels"]
        self.assertEqual(row.pop("stock_profile"), dict(available=True, counting_supply=11, sampled_shot=4,
                         computed_requirement=10, first_crossing=4, window_position="below", filter=6))
        self.assertEqual(measured, baseline)
        self.assertIsNone(row["required"])
        self.assertIsNone(row["profile_depth"])
        self.assertIsNone(row["replay_depth"])
        self.assertEqual(measured["compared"], 0)

    def test_authored_percent_can_cross_in_a_different_stock_row(self):
        path, _ = self.record_profile_rejection(6, [7, 10, 12, 14], objects=26, supply=14, draft=11)
        fixture_path = self.archive / f"level_{LEVEL}.json"
        fixture = json.loads(fixture_path.read_text())
        fixture["goal"].update(type="remove_percent", percent=75)
        fixture["products"] = ([{"counts_for_goal": True}] * 14 + [{"counts_for_goal": False}] * 11
                               + [{"counts_for_goal": True, "protected": True}])
        self.write(fixture_path, fixture)
        witness = dict(level=LEVEL, fixture_sha256=hashlib.sha256(fixture_path.read_bytes()).hexdigest(),
                       profile_max_shots=8, beam_width=2, offsets_per_body=3,
                       depths=[dict(depth=n, removed=removed, required=14, shots_used=n, won=n == 4,
                                    shots=[[n / 8, 1, -0.5]] * n)
                               for n, removed in enumerate([7, 10, 12, 14], 1)])
        with path.open("a", encoding="utf-8") as log:
            log.write("PROFILE_WITNESS " + json.dumps(witness) + "\n")
        old = self.report("--stock-profile")
        new = self.report("--authored-threshold")
        row, = new["levels"]
        profile = row["stock_profile"]
        authored = profile.pop("authored_threshold")
        self.assertEqual(new, old)
        self.assertEqual((authored["requirement"], authored["first_crossing"], authored["removed_at_crossing"]),
                         (11, 3, 12))
        self.assertEqual((profile["computed_requirement"], profile["first_crossing"], profile["filter"]), (13, 4, 6))
        self.assertEqual(authored["first_crossing_witness"]["aim_words_be_xyz"], ["3ec000003f800000bf000000"] * 3)
        self.assertIs(authored["first_crossing_witness"]["won"], False)
        self.assertIs(profile["first_crossing_witness"]["won"], True)
        self.assertIs(profile["first_crossing_witness"]["previous_depth_aim_prefix_matches"], False)
        self.assertIsNone(row["replay_depth"])

    def test_authored_threshold_conflicts_leave_legacy_stock_gate_available(self):
        self.record_profile_rejection(6, [7, 10, 12, 14], objects=26, supply=14, draft=11)
        fixture_path = self.archive / f"level_{LEVEL}.json"
        fixture = json.loads(fixture_path.read_text())
        fixture["products"] = ([{"counts_for_goal": True}] * 14 + [{"counts_for_goal": False}] * 12)
        for percent in (70, False, "75"):
            with self.subTest(percent=percent):
                fixture["goal"].update(type="remove_percent", percent=percent)
                self.write(fixture_path, fixture)
                profile = self.report("--authored-threshold")["levels"][0]["stock_profile"]
                self.assertIs(profile["available"], True)
                self.assertEqual(profile["authored_threshold"],
                                 dict(available=False, reason="conflicting_authored_requirement"))
        fixture["goal"]["percent"] = 75
        fixture["products"][0] = {"counts_for_goal": True, "protected": True}
        self.write(fixture_path, fixture)
        profile = self.report("--authored-threshold")["levels"][0]["stock_profile"]
        self.assertEqual(profile["authored_threshold"], dict(available=False, reason="conflicting_authored_supply"))

    def test_authored_id_selector_rejects_stale_native_supply(self):
        self.record_profile_rejection(6, [3, 5, 6], target=5, objects=9, supply=6, draft=5)
        fixture_path = self.archive / f"level_{LEVEL}.json"
        fixture = json.loads(fixture_path.read_text())
        fixture["products"] = ([{"product_id": "apple_can"}] * 5 + [{"product_id": "jam_red"}]
                               + [{"product_id": "jam_red", "protected": True},
                                  {"product_id": "jam_red", "counts_for_goal": False},
                                  {"product_id": "ice_cube"}])
        expected = dict(available=True, requirement=5, first_crossing=2, removed_at_crossing=5)
        for goal, result in (
                (dict(type="remove_tagged", required=5, product_ids=["apple_can", "jam_red"]), expected),
                (dict(type="remove_tagged", required=5, product_ids=["apple_can"]), None),
                (dict(type="remove_tagged", required=5, product_ids=["apple_can"], tag="sweet"), None),
                (dict(type="remove_tagged", required=5, tags=["sweet"]), expected),
                (dict(type="remove_tagged", required=5), None),
                (dict(type="break_ice", required=5, product_ids=["apple_can"], tags=["ignored"]), None),
                (dict(type="break_ice", required=5, product_ids=["apple_can", "jam_red"], tags=["ignored"]), expected),
                (dict(type="break_ice", required=5), expected)):
            with self.subTest(goal=goal):
                fixture["goal"] = goal
                self.write(fixture_path, fixture)
                legacy = self.report("--stock-profile")
                enhanced = self.report("--authored-threshold")
                diagnostic = enhanced["levels"][0]["stock_profile"].pop("authored_threshold")
                self.assertEqual(enhanced, legacy)
                self.assertEqual(diagnostic, result or dict(available=False, reason="conflicting_authored_supply"))

    def test_authored_threshold_can_be_absent_from_available_rows(self):
        for counts, gate in (([], 5), ([1, 2, 3], 6)):
            with self.subTest(counts=counts):
                self.record_profile_rejection(gate, counts, target=5, objects=5, supply=5, draft=4)
                profile = self.report("--authored-threshold")["levels"][0]["stock_profile"]
                self.assertEqual(profile["authored_threshold"], dict(
                    available=True, requirement=4, first_crossing=None, removed_at_crossing=None))
                self.assertEqual(profile["filter"], gate)

    def test_stock_profile_preserves_f5_precedence_and_zero_goal(self):
        for counts, supply, expected in (
                ([2, 3], 3, dict(sampled_shot=2, computed_requirement=2, first_crossing=1,
                                 window_position="below")),
                ([], 3, dict(sampled_shot=None, computed_requirement=0, first_crossing=None,
                             window_position=None))):
            with self.subTest(counts=counts):
                self.record_profile_rejection(5, counts, target=5, objects=4, supply=supply, draft=2)
                row, = self.report("--stock-profile")["levels"]
                self.assertEqual(row["stock_profile"], dict(available=True, filter=5,
                                                           counting_supply=supply, **expected))

    def test_stock_profile_does_not_change_a_verified_route(self):
        baseline = self.report()
        measured = self.report("--stock-profile")
        self.assertEqual(measured, baseline)
        self.assertEqual(measured["levels"][0]["replay_depth"], 2)

    def test_incomplete_stock_profile_evidence_is_unavailable(self):
        path, marker = self.record_profile_rejection(6, [4, 6, 8, 11])
        baseline = self.report()
        original = path.read_text()
        variants = {
            "missing log": None,
            "duplicate profile": original + marker + "\n",
            "native error": original + "SCRIPT ERROR: flow state missing\n",
            "different level": original.replace(f"L{LEVEL}", "L9109"),
            "different object count": original.replace("objects=12", "objects=13"),
            "different draft goal": original.replace("required=9", "required=8"),
            "different counts": original.replace("[4, 6, 8, 11]", "[4, 6, 8, 10]"),
            "supply below counts": original.replace("counting=11", "counting=10"),
            "supply above objects": original.replace("counting=11", "counting=13"),
            "missing marker": original.splitlines()[0] + "\n",
        }
        for cause, transcript in variants.items():
            with self.subTest(cause=cause):
                if transcript is None:
                    path.unlink()
                else:
                    path.write_text(transcript)
                measured = self.report("--stock-profile")
                row, = measured["levels"]
                unavailable = row.pop("stock_profile")
                self.assertEqual(unavailable["available"], False)
                self.assertIsInstance(unavailable["reason"], str)
                self.assertTrue(unavailable["reason"])
                self.assertEqual(measured, baseline)

    def test_stock_profile_rejects_gate_mismatch(self):
        self.record_profile_rejection(6, [5, 7, 8], target=5, objects=9, supply=8, draft=7)
        row, = self.report("--stock-profile")["levels"]
        self.assertIs(row["stock_profile"]["available"], False)

    def test_stock_profile_rejects_a_mistyped_stored_requirement(self):
        for gate, profile, supply, required in ((6, [4, 6, 8, 11], 11, 10.0), (5, [1, 2], 2, True)):
            with self.subTest(required=required):
                self.record_profile_rejection(gate, profile, supply=supply)
                self.record.update(required=required)
                row, = self.report("--stock-profile")["levels"]
                self.assertIs(row["stock_profile"]["available"], False)

    def test_stock_profile_cross_checks_optional_calibration_against_native_log(self):
        for gate, counts, expected in (
                (6, [4, 6, 8, 11], dict(counting_total=11, target_depth=7,
                                        computed_required=10, first_crossing=4)),
                (5, [], dict(counting_total=11, target_depth=7,
                             computed_required=0, first_crossing=None))):
            self.record_profile_rejection(gate, counts)
            baseline = self.report("--stock-profile")
            self.record["profile_calibration"] = expected
            self.assertEqual(self.report("--stock-profile"), baseline)
            without_crossing = {key: value for key, value in expected.items() if key != "first_crossing"}
            variants = (
                None,
                without_crossing,
                dict(expected, computed_required=bool(expected["computed_required"])),
                dict(expected, first_crossing=2),
                dict(expected, counting_total=10),
                dict(expected, target_depth=6),
            )
            for reported in variants:
                with self.subTest(counts=counts, reported=reported):
                    self.record["profile_calibration"] = reported
                    row, = self.report("--stock-profile")["levels"]
                    self.assertEqual(row["stock_profile"], dict(
                        available=False, reason="conflicting_profile_calibration",
                    ))

    def test_stock_profile_handles_nonmonotone_counts(self):
        self.record_profile_rejection(6, [4, 8, 7, 9], target=6, objects=12, supply=9, draft=8)
        row, = self.report("--stock-profile")["levels"]
        self.assertEqual(row["stock_profile"], dict(available=True, counting_supply=9, sampled_shot=4,
                         computed_requirement=8, first_crossing=2, window_position="below", filter=6))

    def crossing_witness_fixture(self):
        path, _ = self.record_profile_rejection(6, [3, 6], target=5, objects=7, supply=6, draft=5)
        raw_fixture = self.archive / f"level_{LEVEL}.json"
        witness = dict(
            level=LEVEL, fixture_sha256=hashlib.sha256(raw_fixture.read_bytes()).hexdigest(),
            profile_max_shots=6, beam_width=2, offsets_per_body=3,
            depths=[
                dict(depth=1, removed=3, required=6, shots_used=1, won=False, shots=[[0.25, 1, -0.5]]),
                dict(depth=2, removed=6, required=6, shots_used=2, won=True,
                     shots=[[-0.25, 1, 0.5], [0.125, 1, -0.25]]),
            ],
        )
        return path, path.read_text(), witness

    def test_stock_profile_reports_only_the_exact_crossing_witness(self):
        path, profile, witness = self.crossing_witness_fixture()
        for used, won in ((2, True), (1, True), (1, False)):
            with self.subTest(shots_used=used, won=won):
                witness["depths"][1].update(shots_used=used, won=won)
                path.write_text(profile + "PROFILE_WITNESS " + json.dumps(witness) + "\n")
                row, = self.report("--stock-profile")["levels"]
                stock = row["stock_profile"]
                self.assertEqual((stock["computed_requirement"], stock["first_crossing"]), (5, 2))
                self.assertEqual(stock["first_crossing_witness"], dict(
                    available=True, depth=2, removed=6, shots_used=used, won=won,
                    aim_words_be_xyz=["be8000003f8000003f000000", "3e0000003f800000be800000"],
                    previous_depth_aim_prefix_matches=False,
                ))
                self.assertIsNone(row["replay_depth"])

    def test_crossing_prefix_is_true_only_for_identical_previous_queued_aims(self):
        path, profile, witness = self.crossing_witness_fixture()
        witness["depths"][0]["shots"] = witness["depths"][1]["shots"][:1]
        path.write_text(profile + "PROFILE_WITNESS " + json.dumps(witness) + "\n")
        row, = self.report("--stock-profile")["levels"]
        crossing = row["stock_profile"]["first_crossing_witness"]
        self.assertIs(crossing["previous_depth_aim_prefix_matches"], True)
        self.assertIsNone(row["replay_depth"])

        witness["depths"][0]["shots"] = [[1e100, 1, 0.5]]
        path.write_text(profile + "PROFILE_WITNESS " + json.dumps(witness) + "\n")
        row, = self.report("--stock-profile")["levels"]
        self.assertEqual(row["stock_profile"]["first_crossing_witness"],
                         dict(crossing, previous_depth_aim_prefix_matches=None))

    def test_first_depth_crossing_has_no_previous_prefix(self):
        path, _ = self.record_profile_rejection(5, [6], target=5, objects=7, supply=6, draft=5)
        raw_fixture = self.archive / f"level_{LEVEL}.json"
        witness = dict(
            level=LEVEL, fixture_sha256=hashlib.sha256(raw_fixture.read_bytes()).hexdigest(),
            profile_max_shots=6, beam_width=2, offsets_per_body=3,
            depths=[dict(depth=1, removed=6, required=6, shots_used=1, won=True, shots=[[0.25, 1, -0.5]])],
        )
        path.write_text(path.read_text() + "PROFILE_WITNESS " + json.dumps(witness) + "\n")
        row, = self.report("--stock-profile")["levels"]
        self.assertIsNone(row["stock_profile"]["first_crossing_witness"]["previous_depth_aim_prefix_matches"])

    def test_invalid_optional_witness_keeps_the_stock_profile(self):
        path, profile, witness = self.crossing_witness_fixture()
        expected, = self.report("--stock-profile")["levels"]
        marker = "PROFILE_WITNESS " + json.dumps(witness) + "\n"
        variants = {
            "duplicate marker": marker + marker,
            "duplicate previous shots": marker.replace(
                '"shots": [[0.25, 1, -0.5]]',
                '"shots": [[0.25, 1, -0.5]], "shots": [[-0.25, 1, 0.5]]', 1,
            ),
            "stale fixture": marker.replace(witness["fixture_sha256"], "0" * 64),
            "different count": marker.replace('"removed": 6', '"removed": 5'),
            "out-of-range aim": marker.replace("0.125", "1e100"),
            "zero-shot win": marker.replace('"shots_used": 2', '"shots_used": 0'),
            "non-Boolean earlier verdict": marker.replace('"won": false', '"won": 0'),
            "deeply nested JSON": "PROFILE_WITNESS " + "[" * 40_000 + "0" + "]" * 40_000 + "\n",
        }
        for cause, transcript in variants.items():
            with self.subTest(cause=cause):
                path.write_text(profile + transcript)
                actual, = self.report("--stock-profile")["levels"]
                self.assertEqual(actual["stock_profile"].pop("first_crossing_witness"),
                                 dict(available=False, reason="invalid_profile_witness"))
                self.assertEqual(actual, expected)

    def test_stock_profile_rejects_a_witness_after_stock_already_won(self):
        _, _, witness = self.crossing_witness_fixture()
        path, _ = self.record_profile_rejection(6, [3, 6, 6], target=5, objects=7, supply=6, draft=5)
        earlier_win = witness["depths"][-1]
        witness["depths"].append(dict(earlier_win, depth=3, won=False,
                                      shots=[*earlier_win["shots"], [0.25, 1, 0.5]]))
        with path.open("a", encoding="utf-8") as log:
            log.write("PROFILE_WITNESS " + json.dumps(witness) + "\n")
        row, = self.report("--stock-profile")["levels"]
        self.assertIs(row["stock_profile"]["available"], True)
        self.assertEqual(row["stock_profile"]["first_crossing_witness"], dict(
            available=False, reason="invalid_profile_witness",
        ))

    def test_unfired_or_conflicting_replay_cannot_be_counted(self):
        for log in ({"removed": [3, 7], "won": False, "unfired_prefix": 3},
                    {"removed": [5, 7], "won": True}):
            with self.subTest(log=log):
                self.replay(log)
                self.assertEqual(self.report()["compared"], 0)

    def test_proof_with_missing_or_nonfinite_aim_cannot_be_counted(self):
        for shots in ([[0, 1, 0]], [[0, 1, 0], [0, float("inf"), 0]]):
            with self.subTest(shots=shots):
                self.write(self.slot / f"solution_{LEVEL}.json", dict(self.proof, shots=shots))
                self.assertEqual(self.report()["compared"], 0)

    def test_verified_gate_eight_win_keeps_its_terminal_rejection(self):
        # Two consecutive stalled shots from the initial zero trigger gate eight.
        counts = [0, 0, 3, 7]
        self.record.update(failed_filter=8, removed_on_replay=counts)
        self.write(self.slot / f"solution_{LEVEL}.json",
                   dict(self.proof, shots=self.proof["shots"] * 2, shots_used=4))
        self.replay({"won": True, "removed": counts})
        row, = self.report()["levels"]
        self.assertEqual((row["failed_filter"], row["classification"], row["replay_depth"]),
                         (8, "within", 4))

    def test_summary_claiming_an_absent_result_is_an_archive_error(self):
        self.report()
        (self.slot / "result.json").unlink()
        process = subprocess.run([sys.executable, str(SCRIPT), str(self.archive)],
                                 capture_output=True, text=True)
        self.assertEqual(process.returncode, 2)
