"""fit.py FILE.json: a similarity (or, with --affine, an affine) from sheet pixels to ground, least squares; names with their residuals.
FILE: {"origin":[lat,lon], "points":{name:[x,y,lat,lon]}, "out":[names tried and left out]}"""
import json, sys, math
import numpy as np
K = 111195.0
class Fit:
    def __init__(s, path, affine=False):
        d = json.load(open(path)); s.d = d; s.o = d['origin']; s.k = math.cos(math.radians(s.o[0])); use = [n for n in d['points'] if n not in d.get('out', [])]; s.use = use
        X = np.array([d['points'][n][:2] for n in use], float); E = np.array([s.en(*d['points'][n][2:]) for n in use])
        if affine:
            A = np.c_[X[:,0], X[:,1], np.ones(len(X))]; c, *_ = np.linalg.lstsq(A, E, rcond=None); s.M = c.T
        else:
            z = X[:,0]-1j*X[:,1]; w = E[:,0]+1j*E[:,1]; (a, b), *_ = np.linalg.lstsq(np.c_[z, np.ones_like(z)], w, rcond=None); s.a = a
            s.M = np.array([[a.real, a.imag, b.real], [a.imag, -a.real, b.imag]])
    def en(s, la, lo): return ((lo-s.o[1])*K*s.k, (la-s.o[0])*K)
    def ll(s, x, y): e, n = s.M @ np.array([x, y, 1.0]); return s.o[0]+n/K, s.o[1]+e/(K*s.k)
    def px(s, la, lo): e, n = s.en(la, lo); return tuple(np.linalg.solve(s.M[:,:2], np.array([e, n])-s.M[:,2]))
    def res(s, n):
        x, y, la, lo = s.d['points'][n]; e, nn = s.en(la, lo); a = s.M @ np.array([x, y, 1.0]); return a[0]-e, a[1]-nn
if __name__ == '__main__':
    F = Fit(sys.argv[1], '--affine' in sys.argv)
    if '--affine' not in sys.argv: print('scale %.4f m a pixel, turned %.2f degrees' % (abs(F.a), math.degrees(np.angle(F.a))))
    for n in F.d['points']: r = F.res(n); print(f"  {n:34} {math.hypot(*r):6.0f} m   E {r[0]:6.0f}  N {r[1]:6.0f}{'' if n in F.use else '   (left out)'}")
    r = [math.hypot(*F.res(n)) for n in F.use]; print('  root mean square %.0f m over %d' % (math.sqrt(sum(x*x for x in r)/len(r)), len(r)))
