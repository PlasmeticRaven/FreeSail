"""Scratch: which of a region's land is seen from the water. Terrain: the region's level-2 tiles as
rebuilt with the model's heights (scratch), pooled to 15" by the block's highest. Eyes: sea points
about a kilometre off the shore, one every ~2 km along it, at EYE_M; rays every half degree out to
VIS_NM; the earth's curve less the navigator's refraction. Writes the seen mask (15") and prints shares."""
import sys, glob, math, json
import numpy as np
sys.path.insert(0, "/home/user/FreeSail"); sys.path.insert(0, "/home/user/FreeSail/tools")
from build_charts import undifferenced, distance_field
from freesail.world.chart import load_manifest
region, tiles_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
EYE_M = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
VIS_NM = float(sys.argv[5]) if len(sys.argv) > 5 else 20.0
m = load_manifest(); e = m["regions"][region]; b = e["bounds"]
P = 5  # 3" cells to a pooled cell: 15"
S0 = round(b["south"] * 1200); W0 = round(b["west"] * 1200)
rows = round((b["north"] - b["south"]) * 1200); cols = round((b["east"] - b["west"]) * 1200)
H = np.full((rows, cols), -32768, np.int32)
for t in e["tiles"]["2"]:
    with np.load(f"{tiles_dir}/{t['name']}.npz", allow_pickle=False) as z:
        el = z["elevation"]; el = undifferenced(el) if int(z["predictor"]) == 2 else el
        r0 = int(z["south_sec"]) // 3 - S0; c0 = int(z["west_sec"]) // 3 - W0
    n = el.shape[0]
    rs, re_ = max(r0, 0), min(r0 + n, rows); cs, ce = max(c0, 0), min(c0 + n, cols)
    if rs < re_ and cs < ce:
        H[rs:re_, cs:ce] = el[rs - r0:re_ - r0, cs - c0:ce - c0]
land3 = H >= 0
R, C = rows // P, cols // P
blk = H[:R * P, :C * P].reshape(R, P, C, P)
top = blk.max(axis=(1, 3)) * 0.1                 # metres, the block's highest
land = (blk >= 0).any(axis=(1, 3))
sea = (blk < 0).all(axis=(1, 3)) & (blk != -32768).all(axis=(1, 3))
lat = b["south"] + (np.arange(R) + 0.5) * P * 3 / 3600.0
mlat = math.cos(math.radians((b["south"] + b["north"]) / 2))
cy = P * 3 / 3600.0 * 111120.0; cx = cy * mlat
# eyes: sea cells with land within ~1 km but none within ~400 m, thinned to one per 2 km block
dist = distance_field(land, cy, cx)
eyes = []
for lo_m, hi_m in ((400, 1400), (7500, 8500)):
  cand = sea & (dist > lo_m) & (dist < hi_m)
  step = max(1, int(round(2000 / cy)))
  for i in range(0, R, step):
    for j in range(0, C, step):
        w = cand[i:i + step, j:j + step]
        if w.any():
            a, q = np.argwhere(w)[0]; eyes.append((i + a, j + q))
Rad = 6371000.0; K = 0.13
seen = np.zeros((R, C), bool)
L = VIS_NM * 1852.0
ds = np.arange(cy, L, min(cx, cy))
ang = np.radians(np.arange(0, 360, 0.5))
for (i, j) in eyes:
    yy = i + np.outer(np.cos(ang), ds) / cy; xx = j + np.outer(np.sin(ang), ds) / cx
    ok = (yy >= 0) & (yy < R) & (xx >= 0) & (xx < C)
    yi = np.clip(yy.astype(int), 0, R - 1); xi = np.clip(xx.astype(int), 0, C - 1)
    h = np.where(ok, np.maximum(top[yi, xi], 0.0), 0.0) - ds ** 2 * (1 - K) / (2 * Rad)
    a = (h - EYE_M) / ds
    prior = np.maximum.accumulate(np.concatenate([np.full((len(ang), 1), -1e9), a[:, :-1]], axis=1), axis=1)
    vis = ok & (a >= prior) & land[yi, xi]
    seen[yi[vis], xi[vis]] = True
np.save(out, seen)
nl = int(land.sum()); ns = int((seen & land).sum())
print(region, "eyes", len(eyes), "eye", EYE_M, "m, to", VIS_NM, "nm: land 15-second cells", nl, "seen", ns, f"{ns / nl:.1%}")
json.dump({"S0": S0, "W0": W0, "P": P}, open(out + ".json", "w"))
