import sys, math
sys.path[:0] = ["/home/user/FreeSail", "/home/user/FreeSail/tools"]
import numpy as np, build_heights as bh, dem_reader
from freesail.world.chart import load_chart
from freesail.world.geo import Position
spec = bh.PIECES["cartagena"]; box = spec["box"]
mosaic = dem_reader.DemMosaic.read([f"{sys.argv[1]}/{n}.tif" for n in spec["tiles"]])
g, _ = bh.build_ground(mosaic, box, bh.load_works("mediterranean-west"))
c = load_chart("mediterranean-west")
L = [x for x in c.heights if x.key == "1s"][0]
rb0, rb1 = int((box["south"] + 90) * 3600), int((box["north"] + 90) * 3600) + 1
cb0, cb1 = int((box["west"] + 180) * 3600), int((box["east"] + 180) * 3600) + 1
w = c.land_heights_window("1s", rb0, rb1, cb0, cb1)
un = np.argwhere(w.land & np.isnan(w.heights))
pits = []
for i, j in un:
    la, lo = (rb0 + i) - 90 * 3600, (cb0 + j) - 180 * 3600
    model = float(g.sample(np.array([la]), np.array([lo]))[0])
    if model > 5.0:
        e = c.elevation_at(Position(la / 3600, lo / 3600))
        nb = [(di, dj) for di in (-1, 0, 1) for dj in (-1, 0, 1) if (di or dj)]
        water = sum(1 for di, dj in nb if not w.land[i + di, j + dj]) if 0 < i < w.land.shape[0]-1 and 0 < j < w.land.shape[1]-1 else -1
        held = sum(1 for di, dj in nb if np.isfinite(w.heights[i + di, j + dj])) if water >= 0 else -1
        pits.append((round(la / 3600, 5), round(lo / 3600, 5), round(model + 0.34, 1), round(e, 2), water, held))
print("intertidal samples", len(un), "with the model over 5 m:", len(pits))
for p in sorted(pits): print(p)
# the Podadera
f = c.feature("podadera-fort")
v, d = bh._highest_within(g, f.lat_deg, f.lon_deg, 100.0)
coslat = math.cos(math.radians(f.lat_deg)); dr = 100 / 30.87; dc = 100 / (30.87 * coslat)
la = np.arange(math.floor(f.lat_deg*3600 - dr), math.ceil(f.lat_deg*3600 + dr) + 1); lo = np.arange(math.floor(f.lon_deg*3600 - dc), math.ceil(f.lon_deg*3600 + dc) + 1)
LA, LO = np.meshgrid(la, lo, indexing="ij")
dd = np.hypot((LA/3600 - f.lat_deg)*111120, (LO/3600 - f.lon_deg)*111120*coslat)
vv = np.where(dd <= 100, g.sample(LA, LO, "raw"), -np.inf); k = np.unravel_index(np.argmax(vv), vv.shape)
print("podadera point", f.lat_deg, f.lon_deg, "reads", c.land_height_at(f.position), "model at point", float(g.sample(np.array([f.lat_deg*3600]), np.array([f.lon_deg*3600]), "raw")[0]))
print("highest within 100 m", round(float(vv[k]),1), "at", LA[k]/3600, LO[k]/3600, "distance", round(float(dd[k])), "layer there", c.land_height_at(Position(LA[k]/3600, LO[k]/3600)))
