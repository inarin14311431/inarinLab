"""Summarize an E10-compatible pose residual CSV using only Python 3.10+."""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

COLUMNS = {"yaw", "pitch", "group", "id", "residual_x_px", "residual_y_px"}


def measure(rows):
    values = defaultdict(list)
    points = defaultdict(set)
    for line, row in enumerate(rows, 2):
        if not COLUMNS <= row.keys() or any(not str(row[k] or "").strip() for k in COLUMNS
                                              if not isinstance(row[k], (float, int))):
            raise ValueError(f"missing fields in row {line}")
        yaw, pitch, dx, dy = (float(row[k]) for k in
                              ("yaw", "pitch", "residual_x_px", "residual_y_px"))
        if not all(math.isfinite(x) for x in [yaw, pitch, dx, dy]):
            raise ValueError(f"non-finite values in row {line}")
        key = (yaw, pitch)
        label = row["group"].strip(), row["id"].strip()
        if label in points[key]:
            raise ValueError(f"duplicate point in row {line}")
        points[key].add(label)
        values[key].append((dx, dy))
    if not values:
        raise ValueError("empty CSV")

    def stats(pairs):
        dist = sorted(math.hypot(x, y) for x, y in pairs)
        return {"n": len(dist),
                "mean_px": round(statistics.mean(dist), 4),
                "median_px": round(statistics.median(dist), 4),
                "p95_px": round(dist[math.ceil(.95 * len(dist)) - 1], 4),
                "max_px": round(dist[-1], 4)}

    return {"poses": [{"yaw": y, "pitch": p, **stats(values[y, p])} for y, p in sorted(values)],
            "same_point_set": all(labels == next(iter(points.values())) for labels in points.values()),
            "point_weighted": stats([point for key in sorted(values) for point in values[key]])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    with args.csv.open(encoding="utf-8-sig", newline="") as source:
        print(json.dumps(measure(csv.DictReader(source)), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
