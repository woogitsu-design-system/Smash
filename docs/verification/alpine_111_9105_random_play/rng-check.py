"""Read back observed aim indices using Godot 4.6's PCG32, without Godot.

See Godot 89cea1439 core/math/random_pcg.{h,cpp} and thirdparty/misc/pcg.{h,cpp}.
This checks RNG choices given reported roster lengths, including partial logs.
"""
import argparse
import json
from pathlib import Path


class Pcg32:
    def __init__(self, seed):
        self.mask = (1 << 64) - 1
        self.increment = (1442695040888963407 << 1) | 1
        self.state = 0
        self.raw()
        self.state = (self.state + seed) & self.mask
        self.raw()

    def raw(self):
        old = self.state
        self.state = (old * 6364136223846793005 + self.increment) & self.mask
        shifted = (((old >> 18) ^ old) >> 27) & 0xFFFFFFFF
        rotate = old >> 59
        return ((shifted >> rotate) | (shifted << ((-rotate) & 31))) & 0xFFFFFFFF

    def index(self, size):
        if size == 1:  # RandomPCG::random takes the equal-endpoint fast path.
            return 0
        threshold = (1 << 32) % size
        while True:
            value = self.raw()
            if value >= threshold:
                return value % size


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    seed, shot, count = 0, 0, 0
    rng = None
    with args.log.open(encoding="utf-8") as log:
        for line_no, line in enumerate(log, 1):
            if not line.startswith("F9_AIM "):
                continue
            row = json.loads(line.removeprefix("F9_AIM "))
            current_seed, current_shot = row["seed"], row["shot"]
            roster = row["eligible_ids"]
            if (type(current_seed) is not int or not 1 <= current_seed <= 20
                    or type(current_shot) is not int or not 1 <= current_shot <= 12
                    or not isinstance(roster, list) or not 1 <= len(roster) <= 23):
                raise SystemExit(f"line {line_no}: invalid seed, shot or roster size")
            if current_seed == seed + 1 and current_shot == 1:
                seed, shot = current_seed, 0
                rng = Pcg32(seed)
            if rng is None or current_seed != seed or current_shot != shot + 1:
                raise SystemExit(f"line {line_no}: discontinuous aim draw stream")
            expected = (rng.index(len(roster)), rng.index(5))
            observed = (row["body_index"], row["offset_index"])
            if any(type(index) is not int for index in observed) or observed != expected:
                raise SystemExit(f"line {line_no}: expected indices {expected}, observed {observed}")
            shot = current_shot
            count += 1
    if not count:
        raise SystemExit("no F9_AIM records")
    print(f"Matched {count} aim draws across {seed} seeded streams (conditional on logged rosters)")


if __name__ == "__main__":
    main()
