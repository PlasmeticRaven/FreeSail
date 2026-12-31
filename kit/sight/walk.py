"""The line walked in plain Python down three levels of greatest heights to the 3-second layer. Scratch.
Returns how high above the water at her place the land hides her (0.0: no land hides anything the sea does not)."""
import math
K = 2.08**2
class Sight:
    def __init__(self, H, levels, value):
        # levels: [(k, G)] coarse to fine, k level-2 cells a side; value(r, c): the 3" layer's metres or None
        self.lv = [(k, memoryview(G.astype('H').tobytes()).cast('H'), G.shape[1]) for k, G in levels]; self.value = value
        self.cells = [0]*(len(levels)+1); self.lines = 0
    def hides(self, r0, c0, r1, c1, D, h1, h2):
        self.lines += 1
        return self._walk(0, r0, c0, r1-r0, c1-c0, 0.0, 1.0, D, h1, h2, 0.0)
    def _walk(self, i, r0, c0, dr, dc, t, t1, D, h1, h2, best):
        last = i == len(self.lv)
        if last: k = 1
        else: k, G, w = self.lv[i]
        floor = math.floor
        a, b, da, db = r0/k, c0/k, dr/k, dc/k
        r, c = floor(a+da*(t+1e-9)), floor(b+db*(t+1e-9))
        sr, sc = (1 if da > 0 else -1), (1 if db > 0 else -1)
        tr = ((r+(da > 0))-a)/da if da else 9.0; tc = ((c+(db > 0))-b)/db if db else 9.0
        ir = abs(1/da) if da else 9.0; ic = abs(1/db) if db else 9.0
        base = D*D/K + h1; n = 0
        while t < t1:
            e = tr if tr < tc else tc
            if e > t1: e = t1
            n += 1
            g = (self.value(r, c) or 0.0) if last else G[r*w+c]/10.0
            if g > 0.0:
                lo = t*D or 1e-6; hi = e*D
                q = g-h1
                if q >= 0: x = base + D*(q/lo - lo/K)
                else:
                    ds = math.sqrt(-K*q); d = lo if ds < lo else hi if ds > hi else ds
                    x = base + D*(q/d - d/K)
                if x > best:
                    if last: best = x
                    else: best = self._walk(i+1, r0, c0, dr, dc, t, e, D, h1, h2, best)
                    if best >= h2: self.cells[i] += n; return best
            t = e
            if tr <= tc: r += sr; tr += ir
            else: c += sc; tc += ic
        self.cells[i] += n
        return best
