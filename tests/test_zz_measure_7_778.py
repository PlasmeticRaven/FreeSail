"""A measuring commit only: prints the smack's thirty readings hove to in each gale of truth
7-778, on whatever system runs it. Not part of the reported hash."""

import platform
import statistics
import sys

import pytest
from test_mends_126 import _gale


def test_measure_7_778_the_smacks_drift_hove_to():
    out = [f"SYSTEM {platform.platform()} python {sys.version.split()[0]}"]
    for wind in (270, 55):
        w = _gale("smack", wind)
        w.run(int(1.5 * 3600))
        hove = [e.tick for e in w.log if e.kind == "ship.hove_to"]
        speeds = []
        for _ in range(30):
            w.run(60)
            speeds.append(float(w.readings.value("speed")) * 1.943844)
        out.append(
            f"WIND {wind} hove {hove[:1]} state {w.captain.state!r} "
            f"max {max(speeds):.4f} median {statistics.median(speeds):.4f} "
            f"mean {statistics.mean(speeds):.4f} READINGS " + " ".join(f"{x:.4f}" for x in speeds)
        )
    pytest.fail("\n".join(out), pytrace=False)
