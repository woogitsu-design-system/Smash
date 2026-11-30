"""M0 visibility and structural novelty filters, operating on layout-tool boxes."""

import itertools
import math
from collections import Counter


def visibility(items, targets):
    """Union of nearer projected boxes, at 9:16 using GameCameraRig's Alpine framing."""
    short = min(1.0, max(0.0, (4 - max(i.top for i in items)) / 1.5))
    pitch = math.atan2(2.75 - (4.10 - 0.2 * short), 7.1) + math.atan(
        0.78 * 0.45 * (1 - 0.05 * short)
    )
    sin, cos = math.sin(pitch), math.cos(pitch)
    boxes = []
    for item in items:
        corners = []
        for a, b, c in itertools.product((-1, 1), repeat=3):
            x = item.x + a * item.half[0]
            y = item.y + b * item.half[1] - 2.75
            z = 7.1 - item.z - c * item.half[2]
            depth = z * cos - y * sin
            corners.append((x / depth, (y * cos + z * sin) / depth, depth))
        xs, ys, zs = zip(*corners)
        boxes.append((min(zs), min(xs), max(xs), min(ys), max(ys), item.item_id))
    nearer = []
    fractions = []
    for _, left, right, bottom, top, uid in sorted(boxes):
        if uid in targets:
            clips = [
                (max(left, l), min(right, r), max(bottom, b), min(top, t))
                for l, r, b, t in nearer
                if l < right and r > left and b < top and t > bottom
            ]
            cuts = sorted({left, right, *(v for rect in clips for v in rect[:2])})
            covered = 0.0
            for x0, x1 in zip(cuts, cuts[1:]):
                end = bottom
                for b, t in sorted((b, t) for l, r, b, t in clips if l < x1 and r > x0):
                    covered += (x1 - x0) * max(0.0, t - max(b, end))
                    end = max(end, t)
            fractions.append(1 - covered / ((right - left) * (top - bottom)))
        nearer.append((left, right, bottom, top))
    return min(fractions, default=0.0)


def signature(items, catalog):
    histogram = Counter()
    tokens = set()
    for i in items:
        mat = catalog[i.product_id]["material"]
        histogram[min(3, max(0, int((i.y - 0.8) * 4 / 3.3))), mat] += 1 / len(items)
        tokens.add(("base" if abs(i.bottom - 0.8) < 0.02 else "body", mat))
        if not i.counts:
            tokens.add(("extra", "decoy"))
        if any(i.rotation):
            tokens.add(("modifier", "rotated"))
    front = []
    for row, col in itertools.product(range(16), range(12)):
        x, y = -1.1 + (col + 0.5) * 2.2 / 12, 0.8 + (row + 0.5) * 3.3 / 16
        hits = [
            (i.z + i.half[2], catalog[i.product_id]["material"])
            for i in items
            if abs(i.x - x) <= i.half[0] and i.bottom <= y <= i.top
        ]
        front.append(max(hits)[1] if hits else "")
    top = []
    for row, col in itertools.product(range(8), repeat=2):
        x, z = ((v + 0.5) * 2.2 / 8 - 1.1 for v in (col, row))
        top.append(
            any(abs(i.x - x) <= i.half[0] and abs(i.z - z) <= i.half[2] for i in items)
        )
    return front, top, histogram, tokens


def distance(a, b):
    front, top = [sum(x != y for x, y in zip(a[k], b[k])) / len(a[k]) for k in (0, 1)]
    hist = sum(abs(a[2][k] - b[2][k]) for k in sorted(a[2].keys() | b[2].keys())) / 2
    return (
        0.4 * front
        + 0.25 * top
        + 0.25 * hist
        + 0.1 * len(a[3] ^ b[3]) / len(a[3] | b[3])
    )


def percentile(values, p):
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    lo = math.floor(index)
    return ordered[lo] + (index - lo) * (ordered[math.ceil(index)] - ordered[lo])
