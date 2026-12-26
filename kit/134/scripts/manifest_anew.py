"""The tool's own `write_manifest`, nothing built and nothing fetched: every region, corridor and
source kept as the last manifest lists it, the world kept as by `--reuse-world`.
Run from the tree's root: PYTHONPATH=. python manifest_anew.py CACHE"""
import sys, yaml
from pathlib import Path
from tools import build_charts as T
cache = Path(sys.argv[1]); cache.mkdir(parents=True, exist_ok=True)
report = []
b = T.Build(cache, True, report)
last = yaml.safe_load((T.CHARTS_DIR / "manifest.yaml").read_text(encoding="utf-8"))
levels = {"0": last["world"]}
for f in (last.get("sources") or {}).get("gebco_2025", {}).get("fetched", []):
    if f.get("file", "").endswith("gebco_2025_geotiff.zip"):
        b.fetched["gebco_2025"].append(T.Fetched(Path(f["file"]), f["url"], f["retrieved"], f["sha256"], f["bytes"]))
np = T.CHARTS_DIR / "unverified-checks.yaml"
notes = yaml.safe_load(np.read_text(encoding="utf-8")) if np.exists() else {}
print(b.write_manifest({}, levels, notes, {}))
print("\n".join(report[-6:]))
