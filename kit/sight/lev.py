"""The coarser levels of greatest heights, from the built layer: size, time to make; and the line's test, four ways. Scratch."""
import sys, time, io, zlib, math, numpy as np
sys.path.insert(0, '../apply')
from freesail.world.chart import load_chart, HeightLayer, HEIGHT_TILE_CELLS
from freesail.world.geo import Position
C = load_chart('channel-west')
L2 = next(x for x in C.heights if x.key == '2'); L1 = next((x for x in C.heights if x.key == '1s'), None)
R0, R1, C0, C1 = int((48+90)*1200), int((51+90)*1200), int((180-7)*1200), int((180-3)*1200)
def whole():
    H = np.zeros((R1-R0, C1-C0), np.uint16); n = HEIGHT_TILE_CELLS
    for ty in range(R0//n, (R1-1)//n+1):
        for tx in range(C0//n, (C1-1)//n+1):
            a = L2._array(ty, tx)
            if a is None: continue
            ra, rb = max(R0, ty*n), min(R1, (ty+1)*n); ca, cb = max(C0, tx*n), min(C1, (tx+1)*n)
            H[ra-R0:rb-R0, ca-C0:cb-C0] = a[ra-ty*n:rb-ty*n, ca-tx*n:cb-tx*n]
    return H
def pool(H, k): return H.reshape(H.shape[0]//k, k, H.shape[1]//k, k).max(axis=(1, 3))
def packed(G):  # as the layer's tiles: differenced along rows, deflated
    d = np.diff(np.concatenate([np.zeros((G.shape[0], 1), np.uint16), G], axis=1).astype(np.int32), axis=1).astype(np.uint16)
    b = io.BytesIO(); np.savez_compressed(b, h=d); return len(b.getvalue())
if __name__ == '__main__':
    t = time.perf_counter(); H = whole(); t1 = time.perf_counter()-t
    print('read %d tiles cold %.3f s; held cells %d highest %.1f' % (len(L2._cache), t1, (H > 0).sum(), H.max()/10))
    for k in (5, 10, 20, 40, 100):
        t = time.perf_counter(); G = pool(H, k); dt = time.perf_counter()-t
        nz = (G > 0).sum()
        print('%3d" cells: %d x %d = %d, %d with land (%.0f%%); in memory %d kB; packed %d kB; made in %.3f s; at 1 m a byte-pair rounded up packed %d kB'
              % (3*k, *G.shape, G.size, nz, 100*nz/G.size, G.nbytes//1024, packed(G)//1024, dt, packed((np.ceil(G/10)).astype(np.uint16))//1024))
