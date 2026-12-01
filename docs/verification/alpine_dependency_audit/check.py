#!/usr/bin/env python3
"""Verify and replay the frozen Alpine support-dependency readback offline."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
import tempfile


ORIGINAL = {
    "freeze.json": "f1ffb3da9a713d96c322aeab5b0fbfd22897ebfd789546bccc2b0d9dfdec40f2",
    "matches.json": "fef67fd79ff2413dbb94c2e7b9579af02724a9b0273452284a305ee68884ac8f",
    "results.json": "42eab3bfe7811815e58506e956e734695b31037f9031474c1d7037d05df37c9d",
}
ORIGINAL_COPIES = {
    "matched-evaluation.md": "alpine-dependency-audit/design/matched-evaluation.md",
    "screen.py": "alpine-dependency-audit/screen/screen.py",
}
FILES = {*ORIGINAL, *ORIGINAL_COPIES, "check.py", "inputs.tar.gz"}
SHA = re.compile("[0-9a-f]{64}")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_files(package):
    file_hashes = {}
    for line in (package / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        expected, separator, name = line.partition("  ")
        need(separator and SHA.fullmatch(expected) and name in FILES and name not in file_hashes,
             f"Invalid manifest entry: {line}")
        data = (package / name).read_bytes()
        need(digest(data) == expected, f"Package file differs: {name}")
        file_hashes[name] = expected
    need(file_hashes.keys() == FILES, "Package manifest entries differ")
    for name, expected in ORIGINAL.items():
        need(file_hashes[name] == expected, f"Original frozen artifact differs: {name}")
    return file_hashes


def archived_inputs(package, expected):
    by_digest = {}
    with tarfile.open(package / "inputs.tar.gz", mode="r|gz") as archive:
        for member in archive:
            name = member.name
            need(member.isfile() and name in expected and name not in by_digest,
                 f"Unexpected tar entry: {name}")
            with archive.extractfile(member) as file:
                data = file.read()
            need(digest(data) == name, f"Archive input differs: {name}")
            by_digest[name] = data
    need(by_digest.keys() == expected, "Pinned archive inputs missing")
    return by_digest


def reconstruct(pins, blobs, temp):
    for name, pinned_sha in pins.items():
        relative = PurePosixPath(name)
        need(relative.parts and not relative.is_absolute() and ".." not in relative.parts
             and relative.as_posix() == name and "\\" not in name, f"Unsafe logical path: {name}")
        local = temp.joinpath(*relative.parts)
        local.parent.mkdir(parents=True, exist_ok=True)
        with local.open("xb") as file:
            file.write(blobs[pinned_sha])


def reproduce(package):
    files = verify_files(package)
    freeze = package / "freeze.json"
    frozen = json.loads(freeze.read_bytes())
    pins = frozen["inputs"]
    by_digest = set(pins.values())
    need(len(pins) == 443 and len(by_digest) == 356 and all(SHA.fullmatch(pin) for pin in by_digest),
         "Pinned input counts or digests differ")
    for exposed, logical in ORIGINAL_COPIES.items():
        need(files[exposed] == pins[logical], f"Exposed original source differs: {exposed}")
    blobs = archived_inputs(package, by_digest)

    with tempfile.TemporaryDirectory(prefix="alpine-dependency-") as directory:
        temp = Path(directory)
        work = temp / "inputs"
        reconstruct(pins, blobs, work)
        script = work / ORIGINAL_COPIES["screen.py"]
        matches, results = temp / "matches.json", temp / "results.json"
        python = [sys.executable, "-I", "-B", "-X", "utf8", str(script)]
        pin = ["--freeze", str(freeze), "--freeze-sha256", ORIGINAL["freeze.json"]]
        subprocess.run([*python, "match", *pin, "--out", str(matches)], cwd=temp, check=True)
        need(matches.read_bytes() == (package / "matches.json").read_bytes(),
             "Reproduced matches differ from original bytes")
        subprocess.run([*python, "join", *pin, "--matches", str(matches),
                        "--matches-sha256", ORIGINAL["matches.json"], "--out", str(results)],
                       cwd=temp, check=True)
        need(results.read_bytes() == (package / "results.json").read_bytes(),
             "Reproduced results differ from original bytes")
    print("Verified 443 pinned inputs (356 distinct payloads). Both original outputs reproduce byte for byte.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        reproduce(args.package.resolve())
    except (OSError, ValueError, KeyError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Can't verify Alpine support-dependency readback: {error}\n")


if __name__ == "__main__":
    main()
