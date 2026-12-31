"""How much of a ship the land hides from an eye: the height above the water, at her place, under which she is hidden.
Heights h1 (eye), g (ground) in metres; distances in miles; K = 2.08^2 (`geo.horizon_nm`). Cells walked exactly. Scratch."""
import math, numpy as np
K = 2.08**2
def crossings(r0, c0, r1, c1, k):
    """The cells of a grid of k by k level-2 cells the line crosses: rows, cols, t in, t out."""
    a, b, dr, dc = r0/k, c0/k, (r1-r0)/k, (c1-c0)/k
    ts = [np.array([0.0, 1.0])]
    for x, d in ((a, dr), (b, dc)):
        if abs(d) > 1e-12:
            lo, hi = sorted((x, x+d)); m = np.arange(math.ceil(lo), math.floor(hi)+1); ts.append((m-x)/d)
    t = np.unique(np.clip(np.concatenate(ts), 0, 1)); mid = (t[:-1]+t[1:])/2
    return np.floor(a+dr*mid).astype(int), np.floor(b+dc*mid).astype(int), t[:-1], t[1:]
def hidden(g, d0, d1, D, h1):
    """g over the cells (m), entered at d0 and left at d1 (nm): greatest height hidden at D by any of them."""
    base = D*D/K + h1
    f = lambda d: base + D*((g-h1)/d - d/K)
    d0 = np.maximum(d0, 1e-6)
    out = np.maximum(f(d0), f(d1))
    low = g < h1
    if low.any():
        ds = np.sqrt(np.maximum(K*(h1-g), 0)); inside = low & (ds > d0) & (ds < d1)
        out = np.where(inside, f(np.where(inside, ds, d1)), out)
    return out
def by_level(G, k, r0, c0, r1, c1, D, h1, skip=0.0):
    """(greatest hidden height by the land of a level, mask of its cells that hide more than the sea does...)"""
    r, c, a, b = crossings(r0, c0, r1, c1, k)
    g = G[r, c]/10.0; land = (g > 0) & (b*D > skip) & (a*D < D-skip)
    if not land.any(): return -1e9, len(r), None
    h = hidden(g[land], a[land]*D, b[land]*D, D, h1)
    return float(h.max()), len(r), (a[land], b[land], h)
def sea_hides(D, h1):
    x = D/2.08 - math.sqrt(h1); return x*x if x > 0 else 0.0
