"""Candidate works in a port's piece: the build's own rule (bump over the 90 m opening of the
land, on relief under 30 m), with no area: where it WOULD lower, clustered, with place."""
import sys, math
sys.path[:0] = ["/home/user/FreeSail", "/home/user/FreeSail/tools"]
import numpy as np, build_heights as bh, dem_reader
from pathlib import Path
piece = sys.argv[1]; spec = bh.PIECES[piece]; box = spec["box"]
if len(sys.argv) > 3: box = dict(zip(("south","north","west","east"), map(float, sys.argv[3].split(","))))
C = Path("/scratch/dem-cache")
M = dem_reader.DemMosaic.read([C / f"{n}.tif" for n in spec["tiles"]])
w = [{"id": "all", "area": dict(box)}]
g, rec = bh.build_ground(M, box, w)
d = g.raw - g.ground
la = np.arange(g.raw.shape[0]) + g.lat0; lo = np.arange(g.raw.shape[1]) + g.lon0
sel = d > 2.0
# clusters by 4-connectivity, flood fill
seen = np.zeros_like(sel); out = []
for a, b in np.argwhere(sel):
    if seen[a, b]: continue
    st = [(a, b)]; seen[a, b] = True; cells = []
    while st:
        x, y = st.pop(); cells.append((x, y))
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            u, v = x+dx, y+dy
            if 0 <= u < sel.shape[0] and 0 <= v < sel.shape[1] and sel[u, v] and not seen[u, v]:
                seen[u, v] = True; st.append((u, v))
    cells = np.array(cells); dd = d[cells[:,0], cells[:,1]]
    k = int(np.argmax(dd)); x, y = cells[k]
    out.append((len(cells), float(dd.max()), la[x]/3600, lo[y]/3600, float(g.raw[x,y]), float(g.ground[x,y]),
                la[cells[:,0]].min()/3600, la[cells[:,0]].max()/3600, lo[cells[:,1]].min()/3600, lo[cells[:,1]].max()/3600))
out.sort(key=lambda t: -t[0])
print(piece, "lowered by the rule with no area:", rec[0]["lowered"] if rec else 0, "samples; clusters over 2 m:", len(out))
for n, mx, a, b, raw, gr, s_, n_, w_, e_ in out[:int(sys.argv[2]) if len(sys.argv) > 2 else 25]:
    print(f"  {n:5d} samples, up to {mx:5.1f} m (model {raw:5.1f} > {gr:5.1f}) at {a:.4f} N {-b:.4f} W; spans {s_:.4f}-{n_:.4f} N {-e_:.4f}-{-w_:.4f} W")
