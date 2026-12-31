exec(open('cost.py').read().split("LV = {")[0])
exec(open('acc2.py').read().split("SETS =")[0].split("print({k")[1].split('\n',1)[1])
import pickle
from walk import Sight
Hp = np.zeros((3648, 4864), np.uint16)   # padded to whole blocks of 64 (the tiles' own grid starts elsewhere; the cost is the same)
Hp[:3600, :4800] = H
P = {'coast 1-20 mi': pairs(2000, (48.05,50.95,-6.95,-3.05), 1, 20, 4), 'Brest 0.3-6 mi': pairs(2000, (48.2,48.45,-4.95,-4.3), 0.3, 6, 3)}
for name, ps in P.items():
    ls = [((a-48)*1200, (b+7)*1200, (c-48)*1200, (d+7)*1200, D) for a,b,c,d,D in ps]
    truth = [by_level(H, 1, *l[:4], l[4], 35.9)[0] >= 35.9 for l in ls]
    for ks in ((4,), (32, 4), (64, 4), (32, 8), (64, 8), (16, 4), (64, 16, 4)):
        s = Sight(Hp, [(k, pool(Hp, k)) for k in ks], value); best = 9e9
        for rep in range(3):
            s.cells = [0]*(len(ks)+1); t = time.perf_counter(); out = [s.hides(*l, 35.9, 35.9) >= 35.9 for l in ls]; best = min(best, time.perf_counter()-t)
        print(f'{name} {[3*k for k in ks]}": {1e6*best/len(ls):.2f} us a line, cells {[round(x/len(ls),1) for x in s.cells]}, not as the 3" whole {sum(a!=b for a,b in zip(out,truth))}')
a = next(v for v in L2._cache.values() if v is not None); t = time.perf_counter()
for _ in range(100): g4 = a.reshape(128,4,128,4).max(axis=(1,3)); g32 = g4.reshape(16,8,16,8).max(axis=(1,3))
print('12" and 96" levels made from a tile: %.2f ms, %d + %d bytes' % (10*(time.perf_counter()-t), g4.nbytes, g32.nbytes))
# the lookout's marks: how many of those in sight today have land between (the mark's own ground within 0.3 mile of it left out)
from datetime import datetime, timezone
S = Sight(Hp, [(32, pool(Hp,32)), (4, pool(Hp,4))], value); when = datetime(1805, 6, 1, 12, tzinfo=timezone.utc)
for n, la, lo in (('Falmouth, Carrick Road', 50.155, -5.035), ('five miles south of Falmouth', 50.05, -5.0), ('off Plymouth', 50.30, -4.15), ('off the Lizard, five miles south', 49.87, -5.2), ('Brest road', 48.35, -4.47), ('off Ushant', 48.40, -5.25)):
    pos = Position(la, lo)
    try: sg = C.in_sight(pos, 35.9, 15.0, 'day', when)
    except TypeError: sg = C.in_sight(pos, 35.9, 15.0, 'day', when.replace(tzinfo=None))
    hid = []
    for x in sg:
        D = x.distance_m/1852
        if D < 0.6: continue
        f = 1-0.3/D; a = ((la-48)*1200, (lo+7)*1200); b = ((x.feature.lat_deg-48)*1200, (x.feature.lon_deg+7)*1200)
        if not (0 <= b[0] < 3600 and 0 <= b[1] < 4800): continue
        h = S._walk(0, a[0], a[1], b[0]-a[0], b[1]-a[1], 0.0, f, D, 35.9, 1e9, 0.0)
        if h >= x.feature.height: hid.append(x.feature.name)
    print(f'{n}: {len(sg)} marks in sight today, {len(hid)} with the land between: {hid[:9]}')
