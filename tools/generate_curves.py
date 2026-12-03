"""Sample the two built-in planar curves on a uniform parameter grid."""

import argparse
import csv
from math import cos, pi, sin
from pathlib import Path


def woven(t):
    u = 2 * pi * t
    return (
        cos(2 * u) + 0.32 * cos(5 * u + 0.31) - 0.12 * sin(8 * u),
        sin(3 * u + 0.55) - 0.24 * cos(4 * u) + 0.11 * sin(7 * u),
    )


def swirl(t):
    u = 2 * pi * t
    radius = 0.45 + 0.52 * t + 0.19 * cos(5 * u)
    angle = 1.6 * u + 0.28 * sin(3 * u)
    return (
        radius * cos(angle) + 0.18 * sin(3 * u),
        0.72 * radius * sin(angle) + 0.25 * cos(4 * u + 0.3),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Root for the two curve CSVs")
    parser.add_argument("--samples", type=int, default=201, help="Points per curve (default: 201)")
    args = parser.parse_args()
    if args.samples < 2:
        parser.error("--samples must be at least 2")

    curves = (woven, swirl)
    for curve in curves:
        path = args.output / curve.__name__ / "raw.csv"
        if path.exists():
            parser.error(f"Output already exists: {path}")
    for curve in curves:
        path = args.output / curve.__name__ / "raw.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("t", "x", "y"))
            for index in range(args.samples):
                t = index / (args.samples - 1)
                writer.writerow(f"{value:.12g}" for value in (t, *curve(t)))
        print(f"CURVE={path.resolve()}")


if __name__ == "__main__":
    main()
