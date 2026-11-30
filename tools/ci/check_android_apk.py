#!/usr/bin/env python3
"""Verify an Android APK's ZIP integrity and campaign assets against the checkout."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from zipfile import BadZipFile, ZipFile
import zlib


REPO = Path(__file__).resolve().parents[2]
LEVEL_DIR = "data/levels"
INDEX = f"{LEVEL_DIR}/index.json"
WORLDS = "data/worlds.json"
# Match the excluded resource roots in the Android export preset.
EXCLUDED_ROOTS = {"assets/design", "assets/docs", "assets/tests", "assets/tools"}
LEGACY_LEVEL = re.compile(r"assets/data/level_([0-9]+)\.json")


def campaign_index(raw):
    index = json.loads(raw)
    if not isinstance(index, dict) or not isinstance(index.get("levels"), list) or not index["levels"]:
        raise ValueError(f"{INDEX} must contain a nonempty levels list")
    rows = index["levels"]
    if index.get("level_count", len(rows)) != len(rows):
        raise ValueError(f"{INDEX} level_count does not match its levels list")
    lab_id_min = index.get("lab_id_min", 9000)
    if type(lab_id_min) is not int or lab_id_min < 2:
        raise ValueError(f"{INDEX} has an invalid lab_id_min")
    levels = {}
    for row in rows:
        level = row.get("id") if isinstance(row, dict) else None
        if type(level) is not int or not 1 <= level < lab_id_min:
            raise ValueError(f"{INDEX} has an invalid campaign level ID: {level!r}")
        if level in levels:
            raise ValueError(f"{INDEX} has a duplicate campaign level ID: {level}")
        name = f"level_{level:02d}.json"
        if row.get("file") != name:
            raise ValueError(f"{INDEX} level {level} must use {name}")
        levels[level] = f"{LEVEL_DIR}/{name}"
    return levels, lab_id_min


def verify(apk, repo):
    index = (repo / INDEX).read_bytes()
    levels, lab_id_min = campaign_index(index)
    expected = {f"assets/{path}" for path in [INDEX, *levels.values()]}
    with ZipFile(apk) as archive:
        members = archive.infolist()
        names = Counter(member.filename for member in members)
        duplicates = sorted(name for name, count in names.items() if count > 1)
        if duplicates:
            raise ValueError(f"duplicate ZIP entry: {duplicates[0]}")
        corrupt = archive.testzip()
        if corrupt is not None:
            raise ValueError(f"corrupt ZIP entry: {corrupt}")
        for member in members:
            name = member.filename
            parts = name.removesuffix("/").split("/")
            if any(part in ("", ".", "..") for part in parts) or "\\" in name:
                raise ValueError(f"invalid ZIP path: {name}")
            if "/".join(parts[:2]) in EXCLUDED_ROOTS:
                raise ValueError(f"excluded directory packaged in APK: {name}")
            if name.startswith(f"assets/{LEVEL_DIR}/") and name not in expected:
                if not (member.is_dir() and name == f"assets/{LEVEL_DIR}/"):
                    raise ValueError(f"unexpected campaign entry: {name}")
            # Exports may also contain older top-level fallback levels still in the checkout.
            legacy = LEGACY_LEVEL.fullmatch(name)
            if legacy is not None:
                source = repo / name.removeprefix("assets/")
                if int(legacy[1]) >= lab_id_min or not source.is_file():
                    raise ValueError(f"unexpected legacy level: {name}")
                if archive.read(member) != source.read_bytes():
                    raise ValueError(f"APK bytes differ from checkout: {name}")
        payload = {INDEX: index, WORLDS: (repo / WORLDS).read_bytes()}
        payload.update((path, (repo / path).read_bytes()) for path in levels.values())
        for path, content in payload.items():
            name = f"assets/{path}"
            if name not in names:
                raise ValueError(f"missing APK entry: {name}")
            if archive.read(name) != content:
                raise ValueError(f"APK bytes differ from checkout: {name}")
    return len(levels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--repo", type=Path, default=REPO, help="checkout to compare with")
    args = parser.parse_args()
    try:
        levels = verify(args.apk, args.repo)
    except (OSError, ValueError, BadZipFile, EOFError, RuntimeError, zlib.error) as exc:
        print(f"APK verification failed: {exc}", file=sys.stderr)
        return 1
    print(f"Verified {levels} campaign levels in {args.apk}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
