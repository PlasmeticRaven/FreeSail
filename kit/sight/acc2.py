import sys, math, random, numpy as np
from lev import *; from line import *
from freesail.world.ships import eye_height_m, rig_height_m
H = whole(); KS = (5, 10, 20, 40); G = {k: pool(H, k) for k in KS}
M = {5: H.reshape(720,5,960,5).mean(axis=(1,3)).round().astype(np.uint16), 20: H.reshape(180,20,240,20).mean(axis=(1,3)).round().astype(np.uint16)}
KINDS = {n: (eye_height_m(f'../apply/data/ships/{n}.yaml'), rig_height_m(f'../apply/data/ships/{n}.yaml')) for n in ('frigate-36','seventy-four','brig','cutter','lugger','smack','boat-yawl-16')}
print({k: (round(a,1), round(b,1)) for k,(a,b) in KINDS.items()})
rng = random.Random(11)
BOX = L1.boxes
def one_whole(b):
    r0, r1 = round((b['south']+90)*3600), round((b['north']+90)*3600); c0, c1 = round((b['west']+180)*3600), round((b['east']+180)*3600)
    return r0, c0, np.nan_to_num(L1.window(r0, r1+1, c0, c1+1))*10
ONES = [(b, one_whole(b)) for b in BOX]
def by_one(lat, lon, la, lo, D, h1):
    for b, (r0, c0, A) in ONES:
        if all(b['south'] < y < b['north'] and b['west'] < x < b['east'] for y, x in ((lat, lon), (la, lo))):
            f = lambda y, x: ((y+90)*3600-r0+0.5, (x+180)*3600-c0+0.5)
            return by_level(A, 1, *f(lat, lon), *f(la, lo), D, h1)[0]

near = pool((H > 0).astype(np.uint16), 20) > 0   # 60" cells with land
def near_land(r, c, n):
    R, Q = int(r)//20, int(c)//20; return near[max(0,R-n):R+n+1, max(0,Q-n):Q+n+1].any()
def sea(lat, lon):
    r, c = (lat-48)*1200, (lon+7)*1200
    if not (1 <= r < 3599 and 1 <= c < 4799) or H[int(r), int(c)] > 0: return False
    e = C.elevation_at(Position(lat, lon)); return e is not None and e < -3.0
def pairs(n, box, dmin, dmax, off):
    s, no, w, e = box; out = []
    while len(out) < n:
        lat, lon = rng.uniform(s, no), rng.uniform(w, e)
        if not near_land((lat-48)*1200, (lon+7)*1200, off) or not sea(lat, lon): continue
        for _ in range(20):
            D, th = rng.uniform(dmin, dmax), rng.uniform(0, 2*math.pi)
            la, lo = lat + D*math.cos(th)/60, lon + D*math.sin(th)/60/math.cos(math.radians(lat))
            if s <= la <= no and w <= lo <= e and sea(la, lo): out.append((lat, lon, la, lo, D)); break
    return out
SETS = {'coast (within ~5 mi of land), 1 to 20 mi': pairs(6000, (48.05,50.95,-6.95,-3.05), 1, 20, 4),
        'coast, 1 to 8 mi': pairs(6000, (48.05,50.95,-6.95,-3.05), 1, 8, 4),
        'Falmouth to the Dodman, 0.3 to 6 mi': pairs(3000, (50.02,50.25,-5.22,-4.75), 0.3, 6, 3),
        'Brest and its approaches, 0.3 to 6 mi': pairs(3000, (48.2,48.45,-4.95,-4.3), 0.3, 6, 3)}
for name, ps in SETS.items():
    ONE = 'Falmouth' in name or 'Brest' in name
    for a, b in (('frigate-36','frigate-36'), ('cutter','lugger'), ('boat-yawl-16','smack')):
        h1, h2 = KINDS[a][0], KINDS[b][1]
        n = bysea = 0; hid = 0; land0 = 0
        res = {k: [0,0] for k in KS}; mean = {k: [0,0] for k in M}; clear = {k: 0 for k in KS}
        fine_cells = {k: 0 for k in KS}; whole_cells = 0; part = 0; ends = 0; one = [0,0,0]; L = 43.0/1852; coarse_cells = {k: 0 for k in KS}
        for lat, lon, la, lo, D in ps:
            if sea_hides(D, h1) >= h2: bysea += 1; continue
            n += 1
            r0, c0, r1, c1 = (lat-48)*1200, (lon+7)*1200, (la-48)*1200, (lo+7)*1200
            t, m, _ = by_level(H, 1, r0, c0, r1, c1, D, h1, 0.0); whole_cells += m
            truth = t >= h2; hid += truth; part += (0.25*h2 < t < h2 and t > sea_hides(D, h1))
            # the block's two ends, 43 m (a frigate's length) apart, broadside to the eye
            u, v = (r1-r0), (c1-c0)*math.cos(math.radians(lat)); q = math.hypot(u, v); er, ec = -v/q*L*20/2, u/q*L*20/2/math.cos(math.radians(lat))
            e1, e2 = (by_level(H, 1, r0, c0, r1+s_*er, c1+s_*ec, D, h1)[0] >= h2 for s_ in (1, -1)); ends += e1 != e2
            if ONE:
                x = by_one(lat, lon, la, lo, D, h1)
                if x is not None: one[0] += 1; one[1] += truth and x < h2; one[2] += (not truth) and x >= h2
            land0 += (t <= -1e8)
            for k in KS:
                x, m, d = by_level(G[k], k, r0, c0, r1, c1, D, h1); coarse_cells[k] += m
                says = x >= h2
                if says and not truth: res[k][0] += 1
                if truth and not says: res[k][1] += 1
                if not says: clear[k] += 1
                else:
                    a_, b_, h_ = d; bad = h_ >= h2; fine_cells[k] += float(((b_-a_)[bad]).sum())*m*k
            for k in M:
                x, m, _ = by_level(M[k], k, r0, c0, r1, c1, D, h1); says = x >= h2
                mean[k][0] += says and not truth; mean[k][1] += truth and not says
        p = lambda x: '%.1f%%' % (100*x/n)
        print(f'\n{name}: {a} sees {b} (eye {h1:.1f}, head {h2:.1f}): {n} pairs above the sea\'s horizon ({bysea} below it); no land under the line {p(land0)}; hidden by the land (3" walked whole) {p(hid)}; {whole_cells/n:.0f} fine cells a line; masts only over the land {p(part)}; her two ends differ {p(ends)}' + (f'; against 1" in {one[0]}: 3" hides wrongly {100*one[1]/max(1,one[0]):.1f}%, shows wrongly {100*one[2]/max(1,one[0]):.1f}%' if ONE else ''))
        for k in KS: print(f'   greatest {3*k}": hides wrongly {p(res[k][0])}, shows wrongly {p(res[k][1])}; clears alone {p(clear[k])}; {coarse_cells[k]/n:.0f} coarse cells; then fine {fine_cells[k]/n:.0f} cells a line')
        for k in M: print(f'   mean {3*k}": hides wrongly {p(mean[k][0])}, shows wrongly {p(mean[k][1])}')
