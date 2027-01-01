"""shoreof(S,N,W,E, seed, a, b, lev, tol): the land model's shore round the land that holds `seed`, from the point nearest `a` to the point nearest `b` with the sea on the left or right as it comes (both ways tried: the shorter unless long=True); [lat, lon] simplified to tol metres"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, dempic
def trace(s, n, w, e, seed, lev=0.5, st=0.5/3600):
    la = np.arange(s, n, st); lo = np.arange(w, e, st); LA, LO = np.meshgrid(la, lo, indexing='ij'); m = dempic.sample(LA, LO) > lev
    i, j = int((seed[0]-s)/st), int((seed[1]-w)/st); assert m[i, j], 'the seed is not on land'
    lab = np.zeros(m.shape, bool); lab[i, j] = True; f = lab.copy()
    while f.any():
        g = np.zeros_like(f); g[1:] |= f[:-1]; g[:-1] |= f[1:]; g[:, 1:] |= f[:, :-1]; g[:, :-1] |= f[:, 1:]; f = g & m & ~lab; lab |= f
    lab = np.pad(lab, 1); k = np.argwhere(lab); i, j = k[0]; p = (i, j); D = [(0,1),(1,0),(0,-1),(-1,0)]; d = 0; out = []
    # walk the edge of cells with the land on the right
    v = (i, j); start = None; d = 0
    def L(i, j): return lab[i, j]
    while True:
        out.append(v)
        # at vertex v (corner between cells), heading d; cells ahead left / ahead right
        for t in (1, 0, 3, 2):  # right, straight, left, back
            nd = (d+t) % 4; a, b = v
            right = {0: (a, b), 1: (a, b-1), 2: (a-1, b-1), 3: (a-1, b)}[nd]; left = {0: (a-1, b), 1: (a, b), 2: (a, b-1), 3: (a-1, b-1)}[nd]
            if L(*right) and not L(*left): d = nd; break
        v = (v[0]+D[d][0], v[1]+D[d][1])
        if v == out[0] and len(out) > 2: break
        if len(out) > 400000: raise SystemExit('no end')
    return [(s+(a-1)*st, w+(b-1)*st) for a, b in out]
def simplify(p, tol, k):
    a = np.array([(x*111195, y*111195*k) for x, y in p]); keep = np.zeros(len(a), bool); keep[[0, -1]] = True; st = [(0, len(a)-1)]
    while st:
        i, j = st.pop()
        if j-i < 2: continue
        u = a[j]-a[i]; n = math.hypot(*u); q = a[i+1:j]-a[i]; d = np.abs(u[0]*q[:, 1]-u[1]*q[:, 0])/n if n > 0 else np.hypot(q[:, 0], q[:, 1]); t = int(d.argmax())
        if d[t] > tol: keep[i+1+t] = True; st += [(i, i+1+t), (i+1+t, j)]
    return [p[i] for i in np.nonzero(keep)[0]]
def shore(box, seed, a, b, lev=0.5, tol=15, far=False):
    r = trace(*box, seed, lev); k = math.cos(math.radians(a[0])); nr = lambda q: min(range(len(r)), key=lambda i: (r[i][0]-q[0])**2+((r[i][1]-q[1])*k)**2); i, j = nr(a), nr(b)
    one = r[i:j+1] if i <= j else r[i:]+r[:j+1]; two = (r[j:i+1] if j <= i else r[j:]+r[:i+1])[::-1]
    L = lambda p: sum(math.hypot(x[0]-y[0], (x[1]-y[1])*k) for x, y in zip(p, p[1:])); c = sorted((one, two), key=L)[1 if far else 0]
    return simplify(c, tol, k)
if __name__ == '__main__':
    r = shore((36.09, 36.15, -5.372, -5.33), (36.125, -5.345), (36.1395, -5.3405), (36.1232, -5.3545)); print(len(r)); print([(round(a, 5), round(b, 5)) for a, b in r][:60])
