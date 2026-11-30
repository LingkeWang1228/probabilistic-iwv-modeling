"""Relative-difference statistics for the collocated satellite tables."""

from pathlib import Path
import random
import re

import numpy as np


EPOCH_FILE = re.compile(r"^(\d{4})(\d{3})_(\d{4})(?:_.*)?\.txt$")


def pair_mean_median(data, *, ordered=False):
    """Find the central pair means by counting ranks in sorted data."""
    values = np.sort(np.asarray(data, dtype=float))
    size = len(values)
    count = size * size if ordered else size * (size + 1) // 2
    lower_indices = 0 if ordered else np.arange(size)

    def value_at(rank):
        lo, hi = values[0], values[-1]
        # Float bisection avoids materialising the matrix of pair means.
        while np.nextafter(lo, hi) < hi:
            mid = lo / 2 + hi / 2
            if not lo < mid < hi:
                break
            ends = np.searchsorted(values, 2 * mid - values, side="right")
            if np.maximum(ends - lower_indices, 0).sum() > rank:
                hi = mid
            else:
                lo = mid
        return hi

    lower = value_at((count - 1) // 2)
    upper = value_at(count // 2) if count % 2 == 0 else lower
    return lower / 2 + upper / 2


def hodges_lehmann(data):
    return pair_mean_median(data)


def hodges_lehmann_approx(data, sample_size=10000, rng=None):
    rng = random if rng is None else rng
    selected = rng.choices(range(len(data)), k=sample_size)
    return pair_mean_median(np.asarray(data)[selected], ordered=True)


def display_statistic(value):
    rounded = f"{value:.6f}"
    return "0.000000" if rounded == "-0.000000" else rounded


def process_files(input_path, output_path, seed=None):
    lines = []
    summaries = []
    total = 0
    rng = random.Random(seed) if seed is not None else None
    for path in sorted(Path(input_path).glob("*.txt")):
        epoch = EPOCH_FILE.fullmatch(path.name)
        if epoch is None or not path.is_file():
            continue
        table = np.loadtxt(path, ndmin=2)
        if table.shape[1] < 8 or not len(table):
            raise ValueError(f"{path.name}: expected a nonempty table with at least eight columns.")
        satellite, numerator, denominator, upstream = table[:, [2, 4, 5, 7]].T
        if not np.isfinite(table[:, [2, 4, 5, 7]]).all() or np.any(denominator == 0):
            raise ValueError(f"{path.name}: invalid inputs in columns 3, 5, 6 or 8.")
        adjusted = upstream * numerator / denominator
        if not np.isfinite(adjusted).all() or np.any(adjusted == 0):
            raise ValueError(f"{path.name}: adjusted GM-LSTM IWV must be finite and nonzero.")
        difference = (satellite - adjusted) / adjusted
        if not np.isfinite(difference).all():
            raise ValueError(f"{path.name}: relative differences must be finite.")
        count = len(difference)
        center = (hodges_lehmann_approx(difference, rng=rng) if count > 10000
                  else hodges_lehmann(difference))
        q25, q75 = np.percentile(difference, [25, 75])
        iqr = q75 - q25
        summaries.append((center, iqr))
        total += count
        lines.append(f"{' '.join(epoch.groups())} {display_statistic(center)} {iqr:.6f}")
    if not summaries:
        raise ValueError("No files matched the YYYYDDD_HHMM table naming convention.")
    mean_center, mean_iqr = np.mean(summaries, axis=0)
    lines.append(f"{total} {display_statistic(mean_center)} {mean_iqr:.6f}")
    Path(output_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
