"""The drowned ground of one region's harbour boxes, measuring only (the lead's 03:26):
level-3 water where the land model's ground (works out, raised to the datum) stands a metre
or more over the highest tide, outside the patches' sea polygons, in 8-joined bodies.
The model's tiles are fetched into a folder of their own and deleted after.

usage: python3 -I drowned_all.py <repo> <region> <dl-dir> <out.json>
"""
import sys, math, json, os, shutil, glob, urllib.error
from pathlib import Path

repo, region, dl, out_path = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
sys.path[:0] = [repo, repo + "/tools", "/root/.local/lib/python3.13/site-packages"]
os.chdir(repo)
import numpy as np, yaml
import build_heights as bh, build_charts, dem_reader
from freesail.world.chart import Tile, load_manifest, load_chart

# the model's 1-degree tiles run to about 100 MB inland of Biscay: the file bound raised for
# this measure alone (the reader's other bounds, tile side, samples and tags, stand)
dem_reader.MAX_BYTES = 150_000_000

CH = Path("data/charts")
m = load_manifest()
r = m["regions"][region]
harb = r.get("harbours") or {}
ch = load_chart(region)
feats = {f.id: f for f in ch.features.values()}

SEA = []
for pth in glob.glob(f"data/charts/overrides/{region}/*.yaml"):
    d = yaml.safe_load(open(pth))
    for q in d.get("patches") or []:
        if q.get("kind") == "sea" and q.get("polygon"):
            SEA.append(q["polygon"])


def in_polys(CL, CO, polys):
    out = np.zeros(CL.shape, bool)
    x, y = CO / 3600, CL / 3600
    for poly in polys:
        ins = np.zeros(CL.shape, bool)
        n = len(poly)
        for i in range(n):
            y1, x1 = poly[i]
            y2, x2 = poly[(i + 1) % n]
            cond = (y1 > y) != (y2 > y)
            xi = (x2 - x1) * (y - y1) / ((y2 - y1) if y2 != y1 else 1e-12) + x1
            ins ^= cond & (x < xi)
        out |= ins
    return out


works = bh.load_works(region) if os.path.exists(f"data/charts/works/{region}.yaml") else []
dl.mkdir(parents=True, exist_ok=True)
log = []
rows, summary = [], {}
for hid, b in harb.items():
    tiles = [
        t
        for t in r["tiles"]["3"]
        if b["south"] * 3600 < int(t["south_sec"]) + 256
        and int(t["south_sec"]) < b["north"] * 3600
        and b["west"] * 3600 < int(t["west_sec"]) + 256
        and int(t["west_sec"]) < b["east"] * 3600
    ]
    if not tiles:
        summary[hid] = {"note": "no level-3 tiles"}
        continue
    lat0 = min(int(t["south_sec"]) for t in tiles)
    lon0 = min(int(t["west_sec"]) for t in tiles)
    lat1 = max(int(t["south_sec"]) for t in tiles) + 256
    lon1 = max(int(t["west_sec"]) for t in tiles) + 256
    R, Cn = (lat1 - lat0) * 2, (lon1 - lon0) * 2
    el = np.full((R, Cn), np.nan)
    names = {}
    for t in tiles:
        tl = Tile.load(CH / "tiles" / "3" / f"{t['name']}.npz")
        i0 = (int(t["south_sec"]) - lat0) * 2
        j0 = (int(t["west_sec"]) - lon0) * 2
        e = tl.elevation.astype(float) * tl.unit_m
        e[tl.elevation == tl.nodata] = np.nan
        el[i0 : i0 + 512, j0 : j0 + 512] = e
        names[(i0, j0)] = t["name"]
    box = {"south": lat0 / 3600, "north": lat1 / 3600, "west": lon0 / 3600, "east": lon1 / 3600}
    need = sorted(bh.tiles_met(box, 30))
    have = []
    for n in need:
        try:
            bh.fetch_tiles([n], dl, m, True, log)
            have.append(dl / f"{n}.tif")
        except urllib.error.HTTPError as e:
            log.append(f"{n}: HTTP {e.code} (no land tile: sea)")
    if not have:
        summary[hid] = {"note": "no model tile (all sea)", "tiles_model": need}
        continue
    M = dem_reader.DemMosaic.read(have)
    g, _ = bh.build_ground(M, box, works)
    clat = lat0 + (np.arange(R) + 0.5) * 0.5
    clon = lon0 + (np.arange(Cn) + 0.5) * 0.5
    CL, CO = np.meshgrid(clat, clon, indexing="ij")
    model = g.sample(CL, CO)
    rz = bh.at_points(build_charts.mean_level_grid(box), CL / 3600, CO / 3600)
    top = bh.at_points(bh.highest_tide_grid(box), CL / 3600, CO / 3600)
    inb = (CL >= b["south"] * 3600) & (CL <= b["north"] * 3600) & (CO >= b["west"] * 3600) & (CO <= b["east"] * 3600)
    water = np.isfinite(el) & (el < 0) & inb
    ground = model + rz
    drowned = water & np.isfinite(ground) & (ground > top + 1.0) & ~in_polys(CL, CO, SEA)
    cy = 0.5 * 30.87
    cx = cy * math.cos(math.radians((b["south"] + b["north"]) / 2))
    land = np.isfinite(el) & (el >= 0)
    over = np.nan_to_num(ground - top, nan=-50.0)
    rr, rc = int(math.ceil(45.0 / cy)), int(math.ceil(45.0 / cx))
    di, dj = np.mgrid[-rr : rr + 1, -rc : rc + 1]
    disk = (di * cy) ** 2 + (dj * cx) ** 2 <= 45.0**2
    opened = bh._filter(bh._filter(over, disk, np.min), disk, np.max)
    touch = np.zeros(land.shape, bool)
    touch[1:] |= land[:-1]; touch[:-1] |= land[1:]; touch[:, 1:] |= land[:, :-1]; touch[:, :-1] |= land[:, 1:]
    dshore = build_charts.distance_field(land, cy, cx)
    lab = np.zeros(drowned.shape, int)
    n = 0
    for a, c0 in np.argwhere(drowned):
        if lab[a, c0]:
            continue
        n += 1
        st = [(a, c0)]
        lab[a, c0] = n
        cells = []
        while st:
            x, y = st.pop()
            cells.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    u, v = x + dx, y + dy
                    if 0 <= u < R and 0 <= v < Cn and drowned[u, v] and not lab[u, v]:
                        lab[u, v] = n
                        st.append((u, v))
        cells = np.array(cells)
        d = dshore[cells[:, 0], cells[:, 1]]
        hi = ground[cells[:, 0], cells[:, 1]] - top[cells[:, 0], cells[:, 1]]
        ci, cj = cells[:, 0], cells[:, 1]
        high5 = int((over[ci, cj] >= 5.0).sum())
        nat5 = int((opened[ci, cj] >= 5.0).sum())
        ys, xs = ci * cy, cj * cx
        if len(cells) > 2:
            ev = np.linalg.eigvalsh(np.cov(np.vstack([ys, xs])))
            elong = float(math.sqrt(max(ev[1], 1e-9) / max(ev[0], 1e-9)))
        else:
            elong = 1.0
        joined = bool(touch[ci, cj].any())
        mla = float(CL[cells[:, 0], cells[:, 1]].mean()) / 3600
        mlo = float(CO[cells[:, 0], cells[:, 1]].mean()) / 3600
        cos = math.cos(math.radians(mla))
        near, nd = None, 1e18
        for fid, f in feats.items():
            dd = math.hypot((f.lat_deg - mla) * 111195, (f.lon_deg - mlo) * 111195 * cos)
            if dd < nd:
                near, nd = fid, dd
        inside = []
        for fid, f in feats.items():
            i = int((f.lat_deg * 3600 - lat0) * 2)
            j = int((f.lon_deg * 3600 - lon0) * 2)
            if 0 <= i < R and 0 <= j < Cn and (lab[max(i - 4, 0) : i + 5, max(j - 4, 0) : j + 5] == n).any():
                inside.append(fid)
        tl = sorted(
            names[(i0, j0)]
            for (i0, j0) in names
            if ((cells[:, 0] >= i0) & (cells[:, 0] < i0 + 512) & (cells[:, 1] >= j0) & (cells[:, 1] < j0 + 512)).any()
        )
        rows.append(
            {
                "region": region,
                "patch": hid,
                "body": n,
                "cells": int(len(cells)),
                "lat": round(mla, 5),
                "lon": round(mlo, 5),
                "past_shore_m": round(float(d.max())),
                "over_tide_m": round(float(hi.max()), 1),
                "high5_cells": high5,
                "natural5_cells": nat5,
                "elongation": round(elong, 1),
                "touches_chart_land": joined,
                "nearest_feature": near,
                "nearest_name": feats[near].name if near else None,
                "nearest_m": round(nd),
                "marks_in_body": inside,
                "tiles": tl,
            }
        )
    summary[hid] = {
        "drowned_cells": int(drowned.sum()),
        "bodies": n,
        "level3_tiles": len(tiles),
        "model_tiles": [p.name for p in have],
        "model_missing": [x for x in need if dl / f"{x}.tif" not in have],
    }
    print(f"{region}/{hid}: {int(drowned.sum())} cells in {n} bodies", flush=True)
json.dump({"region": region, "rows": rows, "summary": summary, "log": log}, open(out_path, "w"), indent=1)
for p in dl.glob("*.tif"):
    p.unlink()
