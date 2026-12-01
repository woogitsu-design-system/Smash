#!/usr/bin/env python3
"""Report authored support groups credited in one fixture-bound opening replay."""

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import runpy
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gameplay"))
import layout_tool as layout  # noqa: E402


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    require(isinstance(data, dict), f"{path} must contain a JSON object")
    return data, hashlib.sha256(raw).hexdigest()


def support_components(placed):
    parents = {piece.item_id: piece.item_id for piece in placed}

    def root(item_id):
        while parents[item_id] != item_id:
            item_id = parents[item_id]
        return item_id

    for piece in placed:
        for support in piece.supports:
            parents[root(piece.item_id)] = root(support)
    members = defaultdict(list)
    for item_id in sorted(parents):
        members[root(item_id)].append(item_id)
    return {item_id: group[0] for group in members.values() for item_id in group}


def aim_bytes(point):
    require(isinstance(point, list) and len(point) == 3
            and all(type(value) in (int, float) and math.isfinite(value) for value in point),
            "Expected a finite XYZ aim")
    return struct.pack("<fff", *point)


def validate_aim(trace, proof):
    shots = proof["shots"]
    require(isinstance(shots, list) and len(shots) == 1, "Expected exactly one proof aim")
    words = aim_bytes(shots[0])
    require(words == aim_bytes(trace["aim_m"]), "Trace and proof aim coordinates disagree")
    little = proof.get("aim_f32_le_xyz")
    big = proof.get("aim_f32_be_hex")
    require(little is not None or big is not None, "Proof must carry exact aim words")
    if little is not None:
        require(little == words.hex(), "Proof little-endian aim words disagree")
    if big is not None:
        require(big == struct.pack(">fff", *shots[0]).hex(), "Proof big-endian aim words disagree")
    trace_words = trace.get("aim_f32_le_xyz")
    if trace_words is not None:
        require(trace_words == words.hex(), "Trace aim words disagree")
    return words.hex()


def checked_ids(values, label, roster):
    require(isinstance(values, list) and all(isinstance(value, str) for value in values),
            f"{label} must be a list of item IDs")
    unique = set(values)
    require(len(unique) == len(values) and unique <= roster, f"{label} contains duplicate or unknown item IDs")
    return unique


def contact_readback(events, trace, launch, products, components, credited):
    contacts = [event for event in events if event["kind"] == "first_contact"]
    count = trace["contact_callbacks"]
    require(type(count) is int and count == len(contacts), "First-contact callback count disagrees with the events")
    for contact in contacts:
        frame = contact["physics_frame"]
        require(contact["projectile_id"] == launch["projectile_id"] and type(frame) is int
                and frame >= launch["physics_frame"], "First contact does not belong to the opening projectile")
    if not contacts:
        return "not_observed", None
    if len(contacts) != 1:
        return "ambiguous", None
    contact = contacts[0]
    collider = contact["collider"]
    require(isinstance(collider, dict), "First-contact collider must be a JSON object")
    if collider.get("kind") != "product" or collider.get("resolved") is not True:
        return "unresolved", None
    item_id = collider["item_id"]
    require(item_id in products and products[item_id] == collider["product_id"],
            "Resolved first-contact product disagrees with the fixture")
    component = components[item_id]
    return "reported_product", {
        "item_id": item_id,
        "physics_frame": contact["physics_frame"],
        "component": component,
        "credited": item_id in credited,
        "credited_outside_component": sum(components[uid] != component for uid in credited),
    }


def report(fixture_path, recipe_path, trace_path, proof_path):
    fixture, fixture_digest = read_json(fixture_path)
    trace, _ = read_json(trace_path)
    proof, proof_digest = read_json(proof_path)
    level = fixture["id"]
    require(all(type(doc[key]) is int and doc[key] == level
                for doc, key in ((fixture, "id"), (trace, "level"), (proof, "level"))),
            "Fixture, trace and proof level IDs disagree")
    require(trace["fixture_sha256"] == proof["fixture_sha256"] == fixture_digest,
            "Fixture bytes do not match the trace and proof SHA-256")
    require(trace["proof_sha256"] == proof_digest, "Proof bytes do not match the trace SHA-256")
    words = validate_aim(trace, proof)

    recipes = runpy.run_path(str(recipe_path))["LEVELS"]
    matched = [spec for spec in recipes if spec["id"] == level]
    require(len(matched) == 1, "Recipe must contain exactly one entry for the fixture level")
    spec = matched[0]
    catalog = layout.load_products()
    placed = layout.build_layout(spec["layers"], catalog)
    errors = layout.validate_spec(spec, placed, catalog)
    require(not errors, f"Invalid authored layout: {', '.join(errors)}")
    require(layout.to_level_json(spec, placed, catalog) == fixture, "Trusted recipe rebuild does not match the fixture")
    products = {piece.item_id: piece.product_id for piece in placed}
    effective = {piece.item_id for piece in placed if layout.counting_items(spec, [piece], catalog)}
    roster = {piece.item_id: {"product_id": piece.product_id, "counted": piece.item_id in effective,
                              "protected": piece.protected} for piece in placed}
    require(trace["roster"] == roster, "Trace roster disagrees with the rebuilt fixture")

    terminal = trace["terminal"]
    require(trace["status"] == "complete" and trace["errors"] == [] and terminal["load_ok"] is True
            and terminal["flow_state"] in ("READY", "VICTORY", "DEFEAT"),
            "Trace must contain a complete resolved replay")
    events = trace["events"]
    require(isinstance(events, list) and all(isinstance(event, dict) for event in events),
            "Trace events must be a list of JSON objects")
    launches = [event for event in events if event["kind"] == "shot_fired"]
    require(len(launches) == 1 and all(type(value) is int and value == 1 for value in (
        trace["shot_callbacks"], terminal["shots_used"], terminal["queued_aims_fired"], launches[0]["shots_used"],
    )), "Trace must record exactly one fired shot")
    launch = launches[0]
    require(isinstance(launch["projectile_id"], str) and bool(launch["projectile_id"])
            and type(launch["physics_frame"]) is int, "Opening launch has no projectile or physics frame")

    require(checked_ids(terminal["effective_counted_ids"], "Effective counted roster", products.keys()) == effective,
            "Effective counted roster disagrees with the rebuilt fixture")
    credited = checked_ids(terminal["removed_ids"], "Credited IDs", effective)
    gone = checked_ids(terminal["gone_ids"], "Gone IDs", products.keys())
    signals = checked_ids(terminal["item_removed_signal_ids"], "Credited signal IDs", effective)
    removals = [event for event in events if event["kind"] == "item_removed"]
    require(all(type(event["physics_frame"]) is int and event["physics_frame"] >= launch["physics_frame"]
                for event in removals), "Credited events precede the opening shot or have no physics frame")
    event_ids = checked_ids([event["item_id"] for event in removals], "Credited event IDs", effective)
    require(credited == signals == event_ids and credited <= gone
            and type(terminal["removed"]) is int and terminal["removed"] == len(credited),
            "Credited IDs, signals, events, gone IDs or terminal count disagree")

    components = support_components(placed)
    groups = defaultdict(list)
    for item_id in sorted(credited):
        groups[components[item_id]].append(item_id)
    status, contact = contact_readback(events, trace, launch, products, components, credited)
    return {
        "level": level,
        "fixture_sha256": fixture_digest,
        "aim_f32_le_xyz": words,
        "credited_support_groups": dict(sorted(groups.items())),
        "credited_authored_z_m": sorted({row["position"][2] for row in fixture["products"] if row["id"] in credited}),
        "first_contact_status": status,
        "first_contact": contact,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, required=True, help="exact level JSON used by the replay")
    parser.add_argument("--recipe", type=Path, required=True,
                        help="trusted Python chapter recipe with a LEVELS entry for the fixture")
    parser.add_argument("--trace", type=Path, required=True, help="single-shot Alpine observer JSON (127/129 schema)")
    parser.add_argument("--proof", type=Path, required=True, help="the exact one-aim proof JSON used by that trace")
    args = parser.parse_args()
    try:
        result = report(args.fixture, args.recipe, args.trace, args.proof)
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, OverflowError, struct.error) as error:
        parser.exit(2, f"Credited support report rejected: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
