"""Census of the chart's land in levels 2 and 3: land cells per tile, per region, per 1-degree cell,
and the GLO-30 tile names under it. Reads the committed tiles through the game's own Tile loader."""
import json, math, sys, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/user/FreeSail")
from freesail.world.chart import Tile, load_manifest, CHARTS_DIR
m = load_manifest()
out = {"levels": {}, "deg": collections.Counter(), "deg_by_region": collections.defaultdict(set),
       "region_land": collections.Counter(), "tile_land": {}, "over_ceiling": [], "max_dm": 0}
seen = set()
for region, e in m["regions"].items():
    for lv, tiles in e["tiles"].items():
        for t in tiles:
            key = (lv, t["name"])
            p = CHARTS_DIR / "tiles" / lv / f"{t['name']}.npz"
            if key in seen or not p.exists():
                continue
            seen.add(key)
            T = Tile.load(p)
            el = T.elevation
            land = (el >= 0) & (el != T.nodata)
            n = int(land.sum())
            out["tile_land"][f"{lv}/{t['name']}"] = (region, n, int(p.stat().st_size), int(el[land].max()) if n else None)
            out["region_land"][(region, lv)] += n
            if not n:
                continue
            if lv == "2":
                out["max_dm"] = max(out["max_dm"], int(el[land].max()))
                top = int((el == 32767).sum())
                if top: out["over_ceiling"].append((region, t["name"], top))
            rows, cols = np.nonzero(land)
            lat = (T.south_sec + (rows + 0.5) * T.cell_sec) / 3600.0
            lon = (T.west_sec + (cols + 0.5) * T.cell_sec) / 3600.0
            for a, b in set(zip(np.floor(lat).astype(int).tolist(), np.floor(lon).astype(int).tolist())):
                out["deg"][(a, b)] += 1
                out["deg_by_region"][(a, b)].add(region)
def name(a, b):
    return f"Copernicus_DSM_COG_10_{'N' if a>=0 else 'S'}{abs(a):02d}_00_{'E' if b>=0 else 'W'}{abs(b):03d}_00_DEM"
listed = set(Path(sys.argv[1]).read_text().split())
rows = []
for (a, b), k in sorted(out["deg"].items()):
    nm = name(a, b)
    rows.append({"lat": a, "lon": b, "name": nm, "listed": nm in listed, "regions": sorted(out["deg_by_region"][(a, b)])})
json.dump({"deg_tiles": rows,
           "region_land": {f"{r}|{l}": n for (r, l), n in out["region_land"].items()},
           "tile_land": out["tile_land"], "over_ceiling": out["over_ceiling"], "max_dm": out["max_dm"]},
          open(sys.argv[2], "w"), indent=0)
print(len(rows), "one-degree tiles under land;", sum(r["listed"] for r in rows), "in GLO-30's list")
print("not listed:", [r["name"] for r in rows if not r["listed"]])
print("max level-2 land dm", out["max_dm"], "cells at 32767:", sum(x[2] for x in out["over_ceiling"]))
