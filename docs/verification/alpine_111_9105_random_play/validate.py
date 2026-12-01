"""Offline validator for the frozen ordinary 111/9105 F9 diagnostic."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
from typing import NoReturn

FIXTURE_SHA = "7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365"
CATALOG_SHA = "3a21a745d3476e0180058c3adbb1db903b6a9e41547979f9d90eab8839a1e94f"
OFFSETS = ["center", "left", "right", "low", "high"]
LEVEL, PLAYS, AMMO, GOAL, SUPPLY, OBJECTS = 9105, 20, 12, 10, 11, 23
THREE_STAR_CAP, TWO_STAR_CAP, MAX_TICKS = 6, 9, 6000
MAX_WINS, MAX_THREE_STAR_WINS = 9, 1
SHUTDOWN = re.compile(r"ERROR: \d+ resources? still in use at exit \(run with --verbose for details\)\.")
ERROR_LINE = re.compile(r"(?:SCRIPT ERROR:|ERROR:)")
START = {
    "level": LEVEL, "fixture_sha256": FIXTURE_SHA, "mode": "lite", "objects": OBJECTS,
    "goal_required": GOAL, "counting_supply": SUPPLY, "ammo": AMMO,
    "three_star_cap": THREE_STAR_CAP, "two_star_cap": TWO_STAR_CAP,
    "first_seed": 1, "last_seed": PLAYS, "max_ticks_per_settle": MAX_TICKS, "offsets": OFFSETS,
}


class Invalid(ValueError):
    """The available evidence cannot establish a completed diagnostic."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Invalid(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs: list[tuple]) -> dict:
    obj = {}
    for key, value in pairs:
        need(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def invalid_constant(token: str) -> NoReturn:
    raise Invalid(f"invalid numeric token {token}")


def read_json(raw: str | bytes) -> dict:
    try:
        row = json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)
    except Invalid:
        raise
    except (ValueError, UnicodeError, RecursionError) as error:
        raise Invalid(f"malformed JSON: {error}") from error
    need(type(row) is dict, "expected a JSON object")
    return row


def schema(row: dict, exact: dict, *variable: str) -> None:
    need(row.keys() == exact.keys() | set(variable), "unexpected row keys")
    for key, expected in exact.items():
        need(type(row[key]) is type(expected) and row[key] == expected, f"incorrect {key}")


def integer(value: object, lower: int, upper: int, name: str) -> int:
    need(type(value) is int and lower <= value <= upper, f"invalid {name}")
    return value


def f32(value: object) -> float:
    need(type(value) in (int, float), "expected a numeric Vector3 component")
    try:
        converted = struct.unpack(">f", struct.pack(">f", value))[0]
    except (OverflowError, struct.error) as error:
        raise Invalid("Vector3 component outside binary32") from error
    need(math.isfinite(converted), "nonfinite Vector3 component")
    return converted


def vector(value: object) -> tuple[float, float, float]:
    need(type(value) is list and len(value) == 3, "expected a three-component Vector3")
    return tuple(map(f32, value))


def load_inputs(fixture: bytes, catalog: bytes) -> tuple[dict, dict, float]:
    need(digest(fixture) == FIXTURE_SHA, "fixture SHA-256 differs from frozen bytes")
    need(digest(catalog) == CATALOG_SHA, "catalog SHA-256 differs from frozen bytes")
    raw = read_json(fixture)
    authored = {item["id"]: item["product_id"] for item in raw["products"]}
    dimensions = {item["id"]: vector(item["dimensions"]) for item in read_json(catalog)["products"]}
    return authored, dimensions, raw["platform"]["top_y"] - 0.1


class Tape:
    def __init__(self, text: str, native_exit: int | str):
        self.lines = iter(enumerate(text.splitlines(), 1))
        self.native_exit = native_exit
        self.completed: list[dict] = []
        self.line = 0

    def next_row(self) -> tuple[str, dict] | None:
        for self.line, raw in self.lines:
            line = raw.lstrip()
            if line.startswith("F9_"):
                label, sep, payload = raw.partition(" ")
                need(bool(sep) and label.startswith("F9_"), "malformed F9 marker")
                return label, read_json(payload)
            need(not ERROR_LINE.match(line) or bool(SHUTDOWN.fullmatch(line)),
                 f"native error: {line}")
        return None

    def expect(self, label: str, seed: int) -> dict:
        item = self.next_row()
        need(item is not None, f"missing {label}")
        actual, row = item
        if actual == "F9_INCOMPLETE":
            schema(row, {"seed": seed, "completed": len(self.completed)}, "reason")
            need(type(row["reason"]) is str and bool(row["reason"].strip()), "empty incomplete reason")
            need(self.native_exit == 2, "F9_INCOMPLETE with contradictory native exit")
            need(self.next_row() is None, "rows follow F9_INCOMPLETE")
            raise Invalid(f"seed {seed}: {row['reason']}")
        need(actual == label, f"expected {label}, got {actual}")
        return row


def validate_aim(row: dict, seed: int, shot: int, ordered: dict,
                 dimensions: dict, minimum_y: float) -> None:
    schema(row, {"seed": seed, "shot": shot}, "eligible_ids", "body_index", "item_id",
           "product_id", "offset_index", "offset", "origin", "basis_columns", "dimensions", "aim")
    roster = row["eligible_ids"]
    need(type(roster) is list and bool(roster), "eligible roster must be a nonempty array")
    need(all(type(item) is str and item in ordered for item in roster), "unknown eligible item")
    indices = [ordered[item][0] for item in roster]
    need(all(a < b for a, b in zip(indices, indices[1:])), "eligible items out of authored order")
    body_index = integer(row["body_index"], 0, len(roster) - 1, "body_index")
    item = roster[body_index]
    need(row["item_id"] == item and row["product_id"] == ordered[item][1], "aim identity mismatch")
    offset = integer(row["offset_index"], 0, len(OFFSETS) - 1, "offset_index")
    need(row["offset"] == OFFSETS[offset], "offset label mismatch")
    origin = vector(row["origin"])
    need(origin[1] >= minimum_y, "sampled origin below native eligibility threshold")
    basis = row["basis_columns"]
    need(type(basis) is list and len(basis) == 3, "expected three basis columns")
    columns = tuple(map(vector, basis))
    dims = vector(row["dimensions"])
    need(dims == dimensions[row["product_id"]] and all(dim > 0 for dim in dims),
         "dimensions differ from catalog")
    delta = [0.0, 0.0, 0.0]
    if offset:
        axis = 0 if offset <= 2 else 1
        x, y, z = (abs(column[axis]) * dim for column, dim in zip(columns, dims))
        half = 0.5 * (x + y + z)
        delta[axis] = f32(half * (-0.6 if offset in (1, 3) else 0.6))
    expected = tuple(f32(value + component) for value, component in zip(origin, delta))
    need(vector(row["aim"]) == expected, "aim differs from sampled offset")


def validate_shot(row: dict, seed: int, shot: int, before: int) -> tuple[int, str, int]:
    left = AMMO - shot
    schema(row, {"seed": seed, "shot": shot, "fired": True, "shots_used": shot,
                 "shots_left": left, "removed_before": before},
           "settle_ticks", "state", "removed_after", "stars")
    after = integer(row["removed_after"], before, SUPPLY, "removed_after")
    state = row["state"]
    need(state in ("READY", "VICTORY", "DEFEAT"), "invalid settled Gameplay state")
    integer(row["settle_ticks"], 1, MAX_TICKS + (state != "READY"), "settle_ticks")
    stars = integer(row["stars"], 0, 3, "stars")
    if state == "VICTORY":
        expected = 3 if shot <= THREE_STAR_CAP else 2 if shot <= TWO_STAR_CAP else 1
        need(after >= GOAL and stars == expected, "incoherent victory")
    elif state == "READY":
        need(left > 0 and after < GOAL and stars == 0, "incoherent READY after shot")
    else:
        need(left == 0 and after < GOAL and stars == 0, "incoherent defeat")
    return after, state, stars


def play(tape: Tape, seed: int, ordered: dict, dimensions: dict, minimum_y: float) -> dict:
    start = tape.expect("F9_PLAY_START", seed)
    schema(start, {"seed": seed, "initial_state": "READY", "shots_used": 0,
                   "shots_left": AMMO, "removed": 0}, "ready_ticks")
    integer(start["ready_ticks"], 1, MAX_TICKS, "ready_ticks")
    removed = 0
    for shot in range(1, AMMO + 1):
        validate_aim(tape.expect("F9_AIM", seed), seed, shot, ordered, dimensions, minimum_y)
        schema(tape.expect("F9_LAUNCH", seed),
               {"seed": seed, "shot": shot, "fired": True, "has_projectile": True,
                "state": "SHOT_IN_FLIGHT", "shots_used": shot, "shots_left": AMMO - shot})
        removed, state, stars = validate_shot(tape.expect("F9_SHOT", seed), seed, shot, removed)
        if state != "READY":
            ending = {"seed": seed, "state": state, "won": state == "VICTORY", "stars": stars,
                      "shots_used": shot, "shots_left": AMMO - shot, "removed": removed}
            schema(tape.expect("F9_PLAY", seed), ending)
            return ending
    raise Invalid("ammo exhausted without a terminal state")


def tally(plays: list[dict]) -> dict:
    wins = sum(play_end["won"] for play_end in plays)
    return {
        "completed": len(plays),
        "wins": wins,
        "completed_nonwins": len(plays) - wins,
        "three_star_wins": sum(play_end["stars"] == 3 for play_end in plays),
        "shots_in_completed_plays": sum(play_end["shots_used"] for play_end in plays),
    }


def validate(log: bytes, log_sha256: str, native_exit: int | str,
             fixture: bytes, catalog: bytes) -> dict:
    actual_sha = digest(log)
    tape = None
    verdict = None
    error = None
    try:
        need(actual_sha == log_sha256, "raw log SHA-256 differs from receipt")
        authored, dimensions, minimum_y = load_inputs(fixture, catalog)
        ordered = {item: (i, product) for i, (item, product) in enumerate(authored.items())}
        tape = Tape(log.decode("utf-8"), native_exit)
        schema(tape.expect("F9_START", 0), START)
        for seed in range(1, PLAYS + 1):
            tape.completed.append(play(tape, seed, ordered, dimensions, minimum_y))
        summary = tally(tape.completed)
        passed = summary["wins"] <= MAX_WINS and summary["three_star_wins"] <= MAX_THREE_STAR_WINS
        schema(tape.expect("F9_END", PLAYS + 1),
               {"completed": PLAYS, "wins": summary["wins"], "three_star_wins": summary["three_star_wins"],
                "max_wins": MAX_WINS, "max_three_star_wins": MAX_THREE_STAR_WINS, "passed": passed})
        need(tape.next_row() is None, "rows follow F9_END")
        need(type(native_exit) is int and native_exit == 0, f"native exit {native_exit!r}")
        verdict = passed
    except (Invalid, UnicodeError) as problem:
        error = str(problem)
    completed = tape.completed if tape else []
    result = {
        "status": "incomplete" if verdict is None else "complete",
        "passed": verdict,
        "denominator": PLAYS if verdict is not None else None,
        "native_exit": native_exit,
        "log_sha256": actual_sha,
        **tally(completed),
        "plays": completed,
    }
    if error is not None:
        result.update({"error": error, "line": tape.line if tape else None})
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--log-sha256", required=True)
    parser.add_argument("--exit", required=True, dest="native_exit")
    parser.add_argument("--fixture", required=True, type=Path)
    parser.add_argument("--catalog", required=True, type=Path)
    args = parser.parse_args()
    native_exit = args.native_exit
    if re.fullmatch(r"-?\d+", native_exit):
        native_exit = int(native_exit)
    elif native_exit != "timeout":
        parser.error("--exit must be an integer or timeout")
    try:
        result = validate(args.log.read_bytes(), args.log_sha256, native_exit,
                          args.fixture.read_bytes(), args.catalog.read_bytes())
    except OSError as error:
        result = {
            "status": "incomplete", "passed": None, "denominator": None, "error": str(error),
            "native_exit": native_exit, **tally([]), "plays": [],
        }
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
