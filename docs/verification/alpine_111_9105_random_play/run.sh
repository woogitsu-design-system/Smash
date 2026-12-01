#!/bin/bash
set -Eeuo pipefail
umask 077
export PATH=/usr/bin:/bin
export LC_ALL=C

usage() {
    printf 'Usage: %s --preflight|--run NEW_RECEIPT_DIR\n' "$0" >&2
    exit 64
}

die() {
    printf '%s\n' "$*" >&2
    exit 2
}

[[ $# == 2 && ( $1 == --preflight || $1 == --run ) ]] || usage
mode=$1
launcher=$(realpath -e -- "${BASH_SOURCE[0]}")
inputs=$(dirname -- "$launcher")
repo=/workspace/work/Snack-smash
revision=bdaf20bbe3b4b22994d1a67bda8059b60c8ae199
tree=d3e879833558b6a3d2e33be81075865b0e28c0e6
toolchain=/workspace/work/toolchain
engine=$toolchain/bin/Godot_v4.6-stable_linux.x86_64
driver=$inputs/trace_v2.gd
fixture_src=tests/gameplay/alpine_full_solver_matrix/seed_111_level_9105_ordinary/level_9105.json
fixture_rel=tests/gameplay/levels/level_9105.json
fixture_sha=7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365
driver_sha=fb2cbcebd5e2e72d2e1daff0d44001a7a05ec75afa9b3bf1a5b36163b9c41d0b
engine_sha=9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898
roots=(assets data i18n scenes scripts shaders tests tools project.godot)

git_read() {
    env -i PATH="$PATH" LC_ALL=C git --no-optional-locks --no-replace-objects -C "$repo" "$@"
}

digest() {
    sha256sum -- "$1" | cut -d ' ' -f1
}

check_hash() {
    [[ -f $1 && $(digest "$1") == "$2" ]] || die "Digest mismatch for $1"
}

receipt=$(realpath -m -- "$2")
case "$receipt/" in
    "$repo/"*|"$inputs/"*|"$toolchain/"*) die "Receipt must be outside the project, frozen inputs and toolchain" ;;
esac
mkdir -- "$receipt" || die "Receipt must be a new directory with an existing parent"
box=
fixture_state=absent

cleanup() {
    local rc=$? removed=true
    trap - EXIT INT TERM
    if [[ -n $box ]]; then
        rm -rf -- "$box" || removed=false
        [[ ! -e $box && ! -L $box ]] || removed=false
    fi
    if [[ $removed == false && $rc == 0 ]]; then
        rc=2
    fi
    printf '{"mode":"%s","launcher_exit":%d,"owned_box_removed":%s,"fixture_inventory":"%s"}\n' \
        "${mode#--}" "$rc" "$removed" "$fixture_state" > "$receipt/cleanup.json"
    (
        cd -- "$receipt"
        find . -maxdepth 1 -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0r sha256sum > SHA256SUMS
    ) || rc=2
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
exec 3>&2
exec 2>"$receipt/launcher.stderr"

[[ $(git_read rev-parse "$revision^{tree}") == "$tree" ]] || die "Pinned source tree mismatch"
[[ $(uname -s)/$(uname -m) == Linux/x86_64 ]] || die "Expected Linux x86-64"
[[ -x $engine ]] || die "Pinned engine is unavailable"
check_hash "$engine" "$engine_sha"
check_hash "$driver" "$driver_sha"
git_read show "$revision:$fixture_src" > "$receipt/level_9105.json"
check_hash "$receipt/level_9105.json" "$fixture_sha"

box=$(mktemp -d -- /dev/shm/ss-129-f9.XXXXXXXX)
project=$box/project
mkdir -- "$project"
git_read archive "$revision" -- "${roots[@]}" | tar -xf - -C "$project"
cp -- "$driver" "$box/trace_v2.gd"
check_hash "$box/trace_v2.gd" "$driver_sha"
{
    printf 'revision %s\ntree %s\n' "$revision" "$tree"
    printf 'engine %s\ndriver %s\nfixture %s\nlauncher %s\n' \
        "$engine_sha" "$driver_sha" "$fixture_sha" "$(digest "$launcher")"
} > "$receipt/inputs.txt"

stock_paths=(
    project.godot scenes/gameplay/Gameplay.tscn
    data/products.json data/projectile.json data/levels/index.json
    scripts/gameplay/level_loader.gd scripts/gameplay/gameplay.gd
    scripts/gameplay/goal_tracker.gd scripts/gameplay/star_evaluator.gd
    tests/gameplay/support/level_sim.gd tests/gameplay/support/solver.gd
)
for path in "${stock_paths[@]}"; do
    pinned=$(git_read show "$revision:$path" | sha256sum | cut -d ' ' -f1)
    check_hash "$project/$path" "$pinned"
    printf '%s  %s\n' "$pinned" "$path"
done > "$receipt/stock.sha256"

inventory() {
    python3 -I - "$project" "$1" "$fixture_rel" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import sys

project = Path(sys.argv[1])
installed = sys.argv[2] == "installed"
fixture = sys.argv[3]
index = json.loads((project / "data/levels/index.json").read_bytes())["levels"]
if len(index) != 120 or any(e["id"] == 9105 or e["file"] == "level_9105.json" for e in index):
    sys.exit("Campaign index has changed or shadows the lab fixture.")
for rel in ("data/levels/level_9105.json", "data/level_9105.json", fixture):
    path = project / rel
    if rel == fixture and installed:
        if path.is_symlink() or not path.is_file():
            sys.exit("Lab fixture is not a regular file.")
    elif os.path.lexists(path):
        sys.exit(f"Unexpected level path: {rel}")

for path in sorted(project.rglob("*")):
    rel = path.relative_to(project)
    if rel.parts[0] == ".godot" or (installed and rel.as_posix() == fixture):
        continue
    if path.is_symlink():
        print(json.dumps([rel.as_posix(), "link", os.readlink(path)]))
    elif path.is_file():
        with path.open("rb") as stream:
            print(json.dumps([rel.as_posix(), "file", hashlib.file_digest(stream, "sha256").hexdigest()]))
PY
}

require_quiet() {
    python3 -I - <<'PY'
import os
from pathlib import Path
import sys

for path in Path("/proc").glob("[0-9]*/exe"):
    try:
        executable = os.readlink(path)
    except (FileNotFoundError, PermissionError, ProcessLookupError):
        continue
    if Path(executable).name.lower().startswith("godot"):
        sys.exit(f"Local Godot process {path.parent.name} already active.")
PY
}

phase() {
    local name=$1 seconds=$2
    shift 2
    local xdg="$box/$name-xdg"
    mkdir -p -- "$xdg/data" "$xdg/config" "$xdg/cache"
    python3 -I - "$receipt" "$name" "$seconds" "$mode" "$xdg" \
        "$toolchain/deb/usr/lib/x86_64-linux-gnu" "$project" "$engine" "$@" <<'PY'
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

receipt, name, limit, mode, xdg, libraries, project, *argv = sys.argv[1:]
out = Path(receipt)
env = {
    "PATH": "/usr/bin:/bin", "LC_ALL": "C",
    "LD_LIBRARY_PATH": libraries,
    "XDG_DATA_HOME": f"{xdg}/data",
    "XDG_CONFIG_HOME": f"{xdg}/config",
    "XDG_CACHE_HOME": f"{xdg}/cache",
}
spec = {"argv": argv, "env": env, "cwd": project, "timeout_seconds": int(limit)}
(out / f"{name}.argv.json").write_text(json.dumps(spec, indent=2) + "\n")
if mode == "--preflight":
    sys.exit(0)

status = {"returncode": None, "timed_out": False, "executable_started": False}
with (out / f"{name}.log").open("xb", buffering=0) as raw:
    try:
        with subprocess.Popen(argv, cwd=project, env=env, stdin=subprocess.DEVNULL,
                              stdout=raw, stderr=subprocess.STDOUT, start_new_session=True) as child:
            status["executable_started"] = True
            try:
                status["returncode"] = child.wait(timeout=int(limit))
            except subprocess.TimeoutExpired:
                status["timed_out"] = True
                os.killpg(child.pid, signal.SIGKILL)
                status["returncode"] = child.wait()
    except OSError as exc:
        status["error"] = str(exc)
(out / f"{name}.exit.json").write_text(json.dumps(status, indent=2) + "\n")
if status["timed_out"]:
    sys.exit(124)
rc = status["returncode"]
if rc is None:
    sys.exit(125)
sys.exit(rc if rc >= 0 else 128 - rc)
PY
}

if [[ $mode == --run ]]; then
    require_quiet
fi
inventory absent > "$box/exported.jsonl"
phase import 300 --headless --path "$project" --import
(cd -- "$project" && sha256sum --check --status "$receipt/stock.sha256")
inventory absent > "$box/before.jsonl"
python3 -I - "$box/exported.jsonl" "$box/before.jsonl" <<'PY_VERIFY'
import json
from pathlib import Path
import sys

def inventory_rows(filename):
    return {entry[0]: entry[1:] for line in Path(filename).read_text().splitlines()
            for entry in [json.loads(line)]}

exported, imported = map(inventory_rows, sys.argv[1:])
changed = [path for path, value in exported.items() if imported.get(path) != value]
if changed:
    sys.exit(f"Import changed exported source paths: {changed}")
PY_VERIFY
cp -- "$box/before.jsonl" "$receipt/runtime-before.jsonl"
cp -- "$project/data/products.json" "$receipt/products.json"

fixture=$project/$fixture_rel
mkdir -p -- "$(dirname -- "$fixture")"
(set -o noclobber; cat -- "$receipt/level_9105.json" > "$fixture")
fixture_state=installed
check_hash "$fixture" "$fixture_sha"
inventory installed > "$box/installed.jsonl"
cmp -- "$box/before.jsonl" "$box/installed.jsonl"
printf '%s  %s\n' "$(digest "$fixture")" "$fixture_rel" > "$receipt/fixture-before.sha256"

if [[ $mode == --run ]]; then
    require_quiet
fi
native_rc=0
phase f9 900 --headless --path "$project" --fixed-fps 60 -s "$box/trace_v2.gd" -- 9105 || native_rc=$?
check_hash "$fixture" "$fixture_sha"
check_hash "$receipt/level_9105.json" "$fixture_sha"
check_hash "$driver" "$driver_sha"
check_hash "$box/trace_v2.gd" "$driver_sha"
check_hash "$engine" "$engine_sha"
printf '%s  %s\n' "$(digest "$fixture")" "$fixture_rel" > "$receipt/fixture-after.sha256"
rm -- "$fixture"
fixture_state=removed
inventory absent > "$box/after.jsonl"
cmp -- "$box/before.jsonl" "$box/after.jsonl"
fixture_state=restored
printf 'Receipt: %s\n' "$receipt" >&3
exit "$native_rc"
