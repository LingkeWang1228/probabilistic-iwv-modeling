"""Summarize downstream relative differences from collocated IWV tables."""

import argparse
from pathlib import Path

from satellite_statistics import process_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--seed", type=int, default=42, help="Sampling seed for scenes above 10,000 rows.")
    args = parser.parse_args()
    if not args.input_dir.is_dir() or not any(p.is_file() for p in args.input_dir.glob("*.txt")):
        parser.error("The input directory must contain at least one collocated .txt table.")
    if args.summary.exists() or args.summary.parent.resolve() == args.input_dir.resolve():
        parser.error("Use a new summary file outside the input directory.")
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    try:
        process_files(args.input_dir, args.summary, seed=args.seed)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
