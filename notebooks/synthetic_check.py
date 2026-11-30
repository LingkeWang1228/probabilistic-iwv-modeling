"""Run the study's relative-difference summary on synthetic input."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from satellite_statistics import process_files


def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        inputs = root / "inputs"
        inputs.mkdir()
        matrix = np.ones((2, 8))
        matrix[:, 7] = 10
        matrix[:, 2] = [12, 8]
        np.savetxt(inputs / "2025001_1200.txt", matrix)
        summary = root / "summary.txt"
        process_files(inputs, summary)
        first, totals = summary.read_text(encoding="utf-8").splitlines()
        year, day, time, pseudomedian, iqr = first.split()
        assert (year, day, time) == ("2025", "001", "1200")
        np.testing.assert_allclose([float(pseudomedian), float(iqr)], [0, 0.2])
        np.testing.assert_allclose([float(value) for value in totals.split()], [2, 0, 0.2])
    print("Synthetic satellite statistics passed: file summary, pseudo-median and IQR.")


if __name__ == "__main__":
    main()
