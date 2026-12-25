import sys, math, numpy as np
sys.path.insert(0,'.'); sys.path.insert(0,'tools')
from freesail.world.chart import Chart, load_manifest, HEIGHT_LAYERS
from freesail.world.geo import Position as P
import build_heights as bh
c = Chart('mediterranean-west', load_manifest())
B = bh.PIECES['cartagena']['box']; m = 30
la = np.arange(math.ceil(B['south']*3600)-m, math.floor(B['north']*3600)+m+1)
lo = np.arange(math.ceil(B['west']*3600)-m, math.floor(B['east']*3600)+m+1)
H = np.full((len(la), len(lo)), np.nan); E = np.full(H.shape, np.nan)
held = np.zeros(H.shape, bool)
one = [l for l in c.heights if l.key == '1s'][0]
for i, a in enumerate(la):
    for j, b in enumerate(lo):
        p = P(a/3600, b/3600); h = c.land_height_at(p)
        if h is not None: H[i, j] = h
        e = c.elevation_at(p); E[i, j] = np.nan if e is None else e
        held[i, j] = one.value(int(a + 90*3600), int(b + 180*3600)) is not None
inbox = ((la[:, None] >= B['south']*3600) & (la[:, None] <= B['north']*3600) & (lo[None, :] >= B['west']*3600) & (lo[None, :] <= B['east']*3600))
def steps(mask_pair):
    out = []
    for (di, dj) in ((0, 1), (1, 0)):
        a = H[:H.shape[0]-di, :H.shape[1]-dj]; b = H[di:, dj:]
        ha = held[:H.shape[0]-di, :H.shape[1]-dj]; hb = held[di:, dj:]
        ia = inbox[:H.shape[0]-di, :H.shape[1]-dj]; ib = inbox[di:, dj:]
        sel = mask_pair(ha, hb, ia, ib) & np.isfinite(a) & np.isfinite(b)
        d = np.abs(a - b)[sel]
        out.append(d)
    d = np.concatenate(out); return d
both = steps(lambda ha, hb, ia, ib: ha & hb)
seam_edge = steps(lambda ha, hb, ia, ib: (ia != ib))
seam_seen = steps(lambda ha, hb, ia, ib: (ha != hb) & ia & ib)
def q(d): return "n %d, max %.1f, 99%% %.1f, over 10 m %d" % (len(d), d.max(), np.quantile(d, .99), (d > 10).sum())
print("neighbours both held:", q(both))
print("across the piece's edge:", q(seam_edge))
print("held beside not held, inside the box (seen/unseen and the shore's floor):", q(seam_seen))
# pits: inside the box, chart intertidal (0 <= e <= top) with the model over 5 m
top = bh.highest_tide_grid(B); 
import dem_reader as d
C = '/scratch/dem-cache/'
mo = d.DemMosaic([d.read_tile(C + d.tile_name(37, w) + '.tif') for w in (-2, -1)])
LA, LO = np.meshgrid(la, lo, indexing='ij'); model = mo.at(LA, LO)
tp = float(top.sample(np.array([37.58]), np.array([-1.0]))[0][0])
inter = inbox & np.isfinite(E) & (E >= 0) & (E <= tp)
pits = inter & (model > 5)
print("intertidal points with the model over 5 m:", int(pits.sum()), "over 20:", int((inter & (model > 20)).sum()), "max model %.1f" % model[pits].max())
ring = np.zeros(H.shape, bool)
for i, j in zip(*np.nonzero(pits)):
    if 0 < i < H.shape[0]-1 and 0 < j < H.shape[1]-1:
        nb = held[i-1:i+2, j-1:j+2].copy(); nb[1, 1] = True
        ring[i, j] = nb.all()
print("of those ringed by held land on all eight sides:", int(ring.sum()), "(model over 20 m:", int((ring & (model > 20)).sum()), ")")
r2 = np.zeros(H.shape, bool)
for i, j in zip(*np.nonzero(pits)):
    if 0 < i < H.shape[0]-1 and 0 < j < H.shape[1]-1:
        nb = held[i-1:i+2, j-1:j+2]; r2[i, j] = nb.sum() >= 6
print("ringed on six or more of eight:", int(r2.sum()))
np.save('/scratch/p147/pits.npy', np.array([(LA[i,j], LO[i,j], model[i,j], H[i,j]) for i,j in zip(*np.nonzero(pits))]))
print("pit: lat lon model | held nbrs, water nbrs, intertidal nbrs, highest held nbr")
for i, j in zip(*np.nonzero(pits)):
    nb = held[i-1:i+2, j-1:j+2]; ew = E[i-1:i+2, j-1:j+2]; hh = H[i-1:i+2, j-1:j+2]
    print("%.5f %.5f %5.1f | %d %d %d %5.1f" % (LA[i,j]/3600, LO[i,j]/3600, model[i,j], nb.sum(), (ew < 0).sum(), ((ew >= 0) & (ew <= tp)).sum() - 1, np.nanmax(np.where(nb, hh, np.nan)) if nb.any() else -1))
