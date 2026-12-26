"""A probe, to be taken out again: what the rulings' tool says on Windows, over many seeds."""

import collections
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root, at = Path.cwd(), Path(os.environ["RUNNER_TEMP"]) / "probe"
said = collections.Counter()


def one(n: int, more: dict[str, str]) -> tuple[int, dict[str, str], int, str]:
    d = at / f"{'more' if more else 'bare'}-{n}"
    for part in ("freesail", "tools"):
        shutil.copytree(root / part, d / part, ignore=shutil.ignore_patterns("__pycache__"))
    (d / "data").symlink_to(root / "data")
    with (d / "freesail" / "core" / "clock.py").open("a", encoding="utf-8") as f:
        f.write("\n\ndef f():\n    class In:\n        pass\n")
    env = {"PATH": "", "PYTHONPATH": str(d), "PYTHONHASHSEED": str(n)} | more
    r = subprocess.run(
        [sys.executable, "tools/checkpoint_names.py", "--rulings"],
        cwd=d,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    return n, more, r.returncode, r.stdout + r.stderr


jobs = [(n, {}) for n in range(1, 97)]
jobs += [(n, {"SYSTEMROOT": os.environ["SYSTEMROOT"]}) for n in range(1, 33)]
with ThreadPoolExecutor(4) as pool:
    for n, more, code, out in pool.map(lambda j: one(*j), jobs):
        good = "ruled on by nobody" in out
        kind = ("with SYSTEMROOT" if more else "bare", code, "named" if good else "NOT NAMED")
        said[kind] += 1
        if not good and said[kind] <= 6:
            print(f"=== seed {n} {kind}\n{out[-6000:]}", flush=True)
for kind, count in said.items():
    print("PROBE", count, *kind)
