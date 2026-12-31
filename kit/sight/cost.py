import sys, math, time, random, numpy as np
from lev import *; from line import *; from walk import Sight
from freesail.world.geo import bearing_and_distance
H = whole()
def value(r, c): return L2.value(R0+r, C0+c)
LV = {'15': [(5, pool(H,5))], '60+15': [(20, pool(H,20)), (5, pool(H,5))], '120+15': [(40, pool(H,40)), (5, pool(H,5))], 'none (3" alone)': []}
exec(open('acc2.py').read().split("SETS =")[0].split("print({k")[1].split('\n',1)[1])
P = {'coast 1-20 mi': pairs(2000, (48.05,50.95,-6.95,-3.05), 1, 20, 4), 'Brest 0.3-6 mi': pairs(2000, (48.2,48.45,-4.95,-4.3), 0.3, 6, 3),
     'open sea 1-20 mi': [p for p in ((49.3+rng.uniform(-.1,.1), -6.3+rng.uniform(-.1,.1), 49.3+rng.uniform(-.2,.2), -6.0+rng.uniform(-.2,.2), 0) for _ in range(2000))]}
P['open sea 1-20 mi'] = [(a,b,c,d, max(.5, 60*math.hypot(c-a, (d-b)*math.cos(math.radians(a))))) for a,b,c,d,_ in P['open sea 1-20 mi']]
for name, ps in P.items():
    ls = [((a-48)*1200, (b+7)*1200, (c-48)*1200, (d+7)*1200, D) for a,b,c,d,D in ps]
    t = time.perf_counter()
    for a,b,c,d,D in ps: bearing_and_distance(Position(a,b), Position(c,d))
    print(f'{name}: today\'s bearing and distance alone {1e6*(time.perf_counter()-t)/len(ps):.2f} us a pair')
    truth = [max(by_level(H, 1, *l[:4], l[4], 35.9)[0], 0) for l in ls]
    for k, lv in LV.items():
        s = Sight(H, lv, value); best = 9e9
        for rep in range(3):
            s.cells = [0]*(len(lv)+1); t = time.perf_counter(); out = [s.hides(*l, 35.9, 35.9) for l in ls]; best = min(best, time.perf_counter()-t)
        wrong = sum((a >= 35.9) != (b >= 35.9) for a, b in zip(out, truth))
        print(f'   {k:16s} {1e6*best/len(ls):6.2f} us a line; cells a line {[round(x/len(ls),1) for x in s.cells]}; not as the 3" walked whole: {wrong} of {len(ls)}; hidden {sum(x>=35.9 for x in out)}')
