"""Run and resume the optional F9 check on one calibrated lab fixture."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from math import isfinite
from pathlib import Path


DRIVER = Path("tools/gameplay/gen/random_play.gd")
PLAY_COUNT = 20
MAX_WINS = 9
MAX_THREE_STAR_WINS = 1
MAX_TICKS = 6000
OFFSETS = ["center", "left", "right", "low", "high"]


def _seeds(holdout):
    first = PLAY_COUNT + 1 if holdout else 1
    return range(first, first + PLAY_COUNT)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _file_sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        pending = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.close()
            if path.exists():
                pending.chmod(path.stat().st_mode & 0o777)
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _validate(raw, controls, roster):
    events = []
    for line in raw.decode().splitlines():
        if line.startswith("F9_"):
            event, _, payload = line.partition(" ")
            events.append((event, json.loads(payload)))
        elif line.lstrip().startswith(("ERROR:", "SCRIPT ERROR:", "Parse Error:")):
            _require(
                re.fullmatch(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.", line),
                f"Godot error: {line}",
            )
    pending = iter(events)

    def event(expected, **fields):
        label, row = next(pending, ("", None))
        _require(label == expected and isinstance(row, dict), f"Expected {expected}, got {label!r}")
        for key, value in fields.items():
            _require(
                key in row and type(row[key]) is type(value) and row[key] == value,
                f"Invalid {expected}.{key}",
            )
        return row

    event("F9_START", **controls)
    wins = three_star_wins = 0
    ammo = controls["ammo"]
    required = controls["goal_required"]
    supply = controls["counting_supply"]
    for seed in range(controls["first_seed"], controls["last_seed"] + 1):
        ready = event("F9_PLAY_START", seed=seed, initial_state="READY", shots_used=0, shots_left=ammo, removed=0)
        _require(type(ready.get("ready_ticks")) is int and 1 <= ready["ready_ticks"] <= MAX_TICKS,
                 "Invalid initial settle ticks")
        removed = 0
        for shot in range(1, ammo + 1):
            aim = event("F9_AIM", seed=seed, shot=shot)
            ids = aim.get("eligible_ids")
            body_index, offset_index = aim.get("body_index"), aim.get("offset_index")
            point = aim.get("aim")
            _require(
                isinstance(ids, list) and all(isinstance(item, str) for item in ids)
                and ids == [item for item in roster if item in ids]
                and type(body_index) is int and 0 <= body_index < len(ids)
                and type(offset_index) is int and 0 <= offset_index < len(OFFSETS)
                and aim.get("item_id") == ids[body_index]
                and aim.get("product_id") == roster[ids[body_index]]
                and aim.get("offset") == OFFSETS[offset_index]
                and isinstance(point, list) and len(point) == 3
                and all(type(value) in (int, float) and isfinite(value) for value in point),
                "Invalid aim selection",
            )
            event("F9_LAUNCH", seed=seed, shot=shot, fired=True, has_projectile=True,
                  state="SHOT_IN_FLIGHT", shots_used=shot, shots_left=ammo - shot)
            state = event("F9_SHOT", seed=seed, shot=shot, fired=True, shots_used=shot,
                          shots_left=ammo - shot, removed_before=removed)
            flow, removed, ticks = state.get("state"), state.get("removed_after"), state.get("settle_ticks")
            _require(type(removed) is int and state["removed_before"] <= removed <= supply,
                     "Invalid shot removals")
            _require(type(ticks) is int and 1 <= ticks <= MAX_TICKS + (flow in ("VICTORY", "DEFEAT")),
                     "Invalid shot settle ticks")
            won = flow == "VICTORY"
            _require(
                (won and removed >= required)
                or (flow == "READY" and shot < ammo and removed < required)
                or (flow == "DEFEAT" and shot == ammo and removed < required),
                "Invalid shot terminal state",
            )
            stars = 0
            if won:
                stars = 3 if shot <= controls["three_star_cap"] else 2 if shot <= controls["two_star_cap"] else 1
            _require(type(state.get("stars")) is int and state["stars"] == stars, "Invalid star result")
            if flow != "READY":
                event("F9_PLAY", seed=seed, state=flow, won=won, stars=stars, shots_used=shot,
                      shots_left=ammo - shot, removed=removed)
                wins += won
                three_star_wins += stars == 3
                break

    passed = wins <= MAX_WINS and three_star_wins <= MAX_THREE_STAR_WINS
    totals = {"completed": PLAY_COUNT, "wins": wins, "three_star_wins": three_star_wins}
    event("F9_END", **totals, max_wins=MAX_WINS, max_three_star_wins=MAX_THREE_STAR_WINS, passed=passed)
    _require(next(pending, None) is None, "Unexpected record after F9_END")
    return dict(totals, status="pass" if passed else "fail")


def _controls(fixture, catalog, uid, required, fixture_sha, *, holdout=False):
    goal = fixture["goal"]
    _require(type(required) is int and required > 0 and fixture["id"] == uid
             and goal["required"] == required, "Wrong calibrated F9 fixture")
    items = fixture["products"]
    roster = {item["id"]: item["product_id"] for item in items}
    _require(len(roster) == len(items), "Duplicate fixture item")
    products = {p["id"]: p for p in catalog["products"]}
    count = 0
    for item in items:
        if not item["counts_for_goal"] or item.get("protected", False):
            continue
        pid = item["product_id"]
        ids = goal.get("product_ids", [])
        if goal["type"] == "remove_tagged":
            tags = goal.get("tags", [])
            if not (ids or tags) or (ids and pid not in ids) or not set(tags).issubset(products[pid]["tags"]):
                continue
        elif goal["type"] == "break_ice" and (pid not in ids if ids else products[pid]["material"] != "ice"):
            continue
        count += 1
    ammo = fixture["base_shots"]
    three, two = (fixture["stars"][f"{star}_star_max_shots"] for star in ("three", "two"))
    _require(all(type(value) is int for value in (ammo, three, two)) and 1 <= three <= two <= ammo
             and required <= count, "Invalid calibrated F9 controls")
    seeds = _seeds(holdout)
    return {
        "level": uid, "fixture_sha256": fixture_sha, "mode": "lite", "objects": len(items),
        "goal_required": required, "counting_supply": count, "ammo": ammo,
        "three_star_cap": three, "two_star_cap": two,
        "first_seed": seeds[0], "last_seed": seeds[-1],
        "max_ticks_per_settle": MAX_TICKS, "offsets": OFFSETS,
    }, roster


def _cached(path, key, controls, roster, attempt_prefix="random-play-attempt-"):
    try:
        record = json.loads(path.read_bytes())
        name = record["attempt"]
        if (record["id"] != controls["level"] or record["key"] != key
                or type(record["native_exit"]) is not int or record["native_exit"] != 0
                or record["status"] not in ("pass", "fail")
                or not re.fullmatch(re.escape(attempt_prefix) + r"[a-zA-Z0-9_]+", name)):
            return None
        log = path.parent / name / "native.log"
        if log.is_symlink() or log.parent.is_symlink():
            return None
        raw = log.read_bytes()
        if record["native_log_sha256"] != _sha(raw):
            return None
        summary = _validate(raw, controls, roster)
        if all(record.get(k) == v for k, v in summary.items()):
            return record
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, OverflowError):
        pass
    return None


def run_random_play(logs, box, uid, required, fingerprint, timeout, *, holdout=False):
    """Return a measured F9 receipt, or publish incomplete and raise RuntimeError."""
    logs, box = Path(logs).resolve(), Path(box).resolve()
    label = "random-play-holdout" if holdout else "random-play"
    outcome = logs / f"{label}.json"
    attempt_prefix = f"{label}-attempt-"
    receipt = {"id": uid, "status": "incomplete"}
    try:
        _require(type(uid) is int and 9100 <= uid <= 9119, "F9 requires an Alpine v0 level ID")
        name = f"level_{uid}.json"
        fixture = (logs / name).read_bytes()
        stock = (logs / "result.json").read_bytes()
        result = json.loads(stock)
        _require(result["id"] == uid and result["required"] == required
                 and "error" not in result and result["failed_filter"] is None
                 and result.get("three_star_replay") is True,
                 "F9 requires a completed F1–F8 pass")
        index_path = box / "data/levels/index.json"
        index = index_path.read_bytes()
        shadows = [box / folder / name for folder in ("data/levels", "data")]
        _require(all(not path.exists() and not path.is_symlink() for path in shadows)
                 and all(int(row["id"]) != uid for row in json.loads(index)["levels"]),
                 "Campaign level shadows F9 fixture")
        dest = box / "tests/gameplay/levels" / name
        _require(dest.resolve() == dest and not dest.is_symlink()
                 and (not dest.exists() or dest.is_file()), "Unsafe F9 fixture destination")
        engine_path = shutil.which("godot")
        _require(engine_path, "Godot not found")
        engine = Path(engine_path).resolve()
        source_driver = Path(__file__).with_name(DRIVER.name)
        installed_driver = box / DRIVER
        driver_hash = _sha(source_driver.read_bytes())
        _require(driver_hash == _sha(installed_driver.read_bytes()), "Sandbox F9 driver differs from source")
        catalog_path = box / "data/products.json"
        catalog = catalog_path.read_bytes()
        key = {
            "fixture_sha256": _sha(fixture),
            "stock_result_sha256": _sha(stock),
            "catalog_sha256": _sha(catalog),
            "engine_sha256": _file_sha(engine),
            "benchmark_fingerprint": fingerprint,
            "driver_sha256": driver_hash,
            "seeds": list(_seeds(holdout)),
        }
        receipt["key"] = key
        calibrated = json.loads(fixture)
        controls, roster = _controls(calibrated, json.loads(catalog), uid, required,
                                     key["fixture_sha256"], holdout=holdout)
        generated = json.loads((logs.parent / name).read_bytes())
        generated["goal"]["required"] = required
        if generated["goal"]["type"] == "remove_percent":
            generated["goal"]["percent"] = 100 * required // controls["counting_supply"]
        _require(generated == calibrated, "Calibrated F9 fixture differs from generated layout")
        completed = _cached(outcome, key, controls, roster, attempt_prefix=attempt_prefix)
        if completed is not None:
            return completed

        attempt = Path(tempfile.mkdtemp(prefix=attempt_prefix, dir=logs))
        native_log = attempt / "native.log"
        receipt["attempt"] = attempt.name
        command = [
            str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
            "-s", "res://" + DRIVER.as_posix(), "--", str(uid), key["fixture_sha256"], str(required),
        ]
        if holdout:
            command.append("holdout")
        prior = dest.read_bytes() if dest.exists() else None
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SOLVE_", "LAB_"))}
        try:
            _write_atomic(dest, fixture)
            _require(dest.read_bytes() == fixture, "Installed F9 fixture differs")
            with tempfile.TemporaryDirectory(prefix="f9-userdata-") as directory, native_log.open("wb") as log:
                for kind in ("CACHE", "CONFIG", "DATA"):
                    env[f"XDG_{kind}_HOME"] = str(Path(directory) / kind.lower())
                proc = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
            receipt["native_exit"] = proc.returncode
            _require(
                dest.read_bytes() == fixture and all(not path.exists() and not path.is_symlink() for path in shadows)
                and _sha(installed_driver.read_bytes()) == driver_hash
                and _file_sha(engine) == key["engine_sha256"]
                and index_path.read_bytes() == index and catalog_path.read_bytes() == catalog
                and (logs / name).read_bytes() == fixture and (logs / "result.json").read_bytes() == stock,
                "F9 input identity changed during native run",
            )
        finally:
            try:
                if prior is None:
                    dest.unlink(missing_ok=True)
                else:
                    _write_atomic(dest, prior)
            finally:
                if native_log.is_file():
                    raw = native_log.read_bytes()
                    receipt["native_log_sha256"] = _sha(raw)
        _require(dest.read_bytes() == prior if prior is not None else not dest.exists(),
                 "F9 fixture was not restored")
        _require(proc.returncode == 0, f"Native F9 ended with code {proc.returncode}")
        receipt.update(_validate(raw, controls, roster))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.TimeoutExpired,
            KeyboardInterrupt, OverflowError) as exc:
        if isinstance(exc, subprocess.TimeoutExpired):
            receipt["native_exit"] = "timeout"
        receipt.update(status="incomplete", error=str(exc) or type(exc).__name__)
        _write_atomic(outcome, (json.dumps(receipt, indent=2) + "\n").encode())
        if isinstance(exc, KeyboardInterrupt):
            raise
        raise RuntimeError(f"F9 incomplete: {outcome}: {receipt['error']}") from exc
    _write_atomic(outcome, (json.dumps(receipt, indent=2) + "\n").encode())
    return receipt
