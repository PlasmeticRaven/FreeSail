"""dempic.py S N W E OUT H: the land model (Copernicus GLO-30) shaded, sea blue (<=0.3 m), low ground (<4 m) olive, with a grid of a hundredth of a degree."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/KIT/p147'); import demread
C = '/KIT/dem-cache/Copernicus_DSM_COG_10_N%02d_00_W%03d_00_DEM.tif'; _c = {}
def tile(la, lo):
    k = (la, lo)
    if k not in _c:
        r = demread.read(C % (la, -lo)); _c[k] = r[0] if isinstance(r, tuple) else r
    return _c[k]
def sample(la, lo):
    """bilinear over the tile's posts (pixel is point; the north-west post at la0+1, lo0)"""
    out = np.full(la.shape, np.nan)
    for a in np.unique(np.floor(la)):
        for o in np.unique(np.floor(lo)):
            m = (np.floor(la) == a) & (np.floor(lo) == o)
            if not m.any(): continue
            g = tile(int(a), int(o)); H, W = g.shape; r = (a+1-la[m])*H; c = (lo[m]-o)*W
            i = np.clip(r.astype(int), 0, H-2); j = np.clip(c.astype(int), 0, W-2); u, v = np.clip(r-i, 0, 1), np.clip(c-j, 0, 1)
            out[m] = (g[i,j]*(1-u)*(1-v)+g[i+1,j]*u*(1-v)+g[i,j+1]*(1-u)*v+g[i+1,j+1]*u*v)
    return out
if __name__ == '__main__':
    s, n, w, e = map(float, sys.argv[1:5]); H = int(sys.argv[6]); k = math.cos(math.radians((s+n)/2)); W = int(H*(e-w)*k/(n-s))
    la, lo = np.meshgrid(n-(np.arange(H)+.5)*(n-s)/H, w+(np.arange(W)+.5)*(e-w)/W, indexing='ij'); z = sample(la, lo)
    px = (n-s)/H*111195; gy, gx = np.gradient(z, px); sh = np.clip(0.75+0.5*(gx*-0.7+gy*-0.7)/np.sqrt(1+gx**2+gy**2)*1.0, 0.15, 1)
    im = np.stack([235*sh, 215*sh, 180*sh], -1); im[z < 4] = (170, 170, 70); im[z <= 0.3] = (150, 200, 240)
    p = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(p); st = 0.01 if n-s > 0.03 else 0.005
    t = math.ceil(s/st)*st
    while t < n: y = (n-t)/(n-s)*H; d.line((0, y, W, y), fill=(120, 120, 120)); d.text((2, y+1), f'{t:.3f}', fill=(200, 0, 0)); t += st
    t = math.ceil(w/st)*st
    while t < e: x = (t-w)/(e-w)*W; d.line((x, 0, x, H), fill=(120, 120, 120)); d.text((x+1, 2), f'{t:.3f}', fill=(200, 0, 0)); t += st
    p.save(sys.argv[5]); print(W, H, f'{px:.2f} m a pixel')
