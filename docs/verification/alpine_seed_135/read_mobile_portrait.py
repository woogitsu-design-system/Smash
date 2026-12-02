"""Read the archived 135 Mobile portrait with a local Git checkout."""

import runpy
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace


NESTED_READBACK = """
from pathlib import Path
import runpy
import sys

checkout, script, *options = sys.argv[1:]
sys.path.insert(0, str(Path(script).parent))
readback = runpy.run_path(script)["main"]
readback.__globals__["REPO"] = Path(checkout)
sys.argv = [script, *options]
raise SystemExit(readback())
"""


def main():
    if len(sys.argv) < 3:
        raise SystemExit("Pass the extracted run.py, the local checkout and the readback options.")
    entry, checkout, *options = sys.argv[1:]
    runner_path = Path(entry).resolve()
    checkout_path = Path(checkout).resolve()

    def archived_check_output(argv, **kwargs):
        # The outer reader regrades the original Full archive in a Python child.
        if argv[:2] == [sys.executable, "-B"] and argv[3:4] == ["readback"]:
            argv = [*argv[:2], "-c", NESTED_READBACK, str(checkout_path), *argv[2:]]
        return subprocess.check_output(argv, **kwargs)

    sys.path.insert(0, str(runner_path.parent))
    readback = runpy.run_path(str(runner_path))["main"]
    readback.__globals__["REPO"] = checkout_path
    readback.__globals__["subprocess"] = SimpleNamespace(
        run=subprocess.run, check_output=archived_check_output,
    )
    sys.argv = [str(runner_path), "readback", *options]
    return readback()


if __name__ == "__main__":
    raise SystemExit(main())
