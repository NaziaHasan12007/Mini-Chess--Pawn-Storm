"""Run with python benchmarks/benchmark_ordering.py --depth 3."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from afroza_ai.ordering.benchmark import compare, fixtures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--seconds", type=float, default=20,
                        help="Time limit per search in seconds")
    args = parser.parse_args()
    if args.depth < 1 or args.seconds <= 0:
        parser.error("depth and seconds must be positive")
    for name, position in fixtures():
        print(json.dumps({"position": name, **compare(position, args.depth,
                                                      args.seconds)}, sort_keys=True))


if __name__ == "__main__":
    main()
