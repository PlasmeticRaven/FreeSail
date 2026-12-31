"""Where no height is built: three answers held against the 3-second layer, on channel-west where the truth is known. And the features against the layer."""
import yaml, collections
exec(open('cost.py').read().split("LV = {")[0]); exec(open('acc2.py').read().split("SETS =")[0].split("print({k")[1].split('\n',1)[1])
from freesail.world.ships import eye_height_m, rig_height_m
KINDS = {n: (eye_height_m(f'../apply/data/ships/{n}.yaml'), rig_height_m(f'../apply/data/ships/{n}.yaml')) for n in ('frigate-36','cutter','lugger','smack','boat-yawl-16')}
fs = yaml.safe_load(open('../apply/data/charts/features/channel-west.yaml')); fs = fs['features'] if isinstance(fs, dict) else fs
from freesail.api.viewer_coast import STAND_IN_KINDS, STAND_IN_M, RISE_SLOPE
land = H > 0
S = np.where(land, 60, 0).astype(np.uint16); used = 0
rows = np.arange(3600)[:, None]; 
for f in fs:
    h = f.get('height_m')
    if f['kind'] not in STAND_IN_KINDS or not h: continue
    la, lo = (f['position'][0], f['position'][1]) if isinstance(f.get('position'), (list, tuple)) else (f.get('lat_deg') or f.get('lat'), f.get('lon_deg') or f.get('lon'))
    r, c = (la-48)*1200, (lo+7)*1200; R = max(RISE_SLOPE*h, float(f.get('extent_m') or 0)); n = int(R/60)+2
    r0, r1, c0, c1 = max(0,int(r)-n), min(3600,int(r)+n), max(0,int(c)-n), min(4800,int(c)+n)
    y, x = np.mgrid[r0:r1, c0:c1]; d = np.hypot((y+.5-r)*92.6, (x+.5-c)*92.6*math.cos(math.radians(la)))/R
    z = np.where(d < 1, h*0.5*(1+np.cos(math.pi*np.minimum(d,1))), 0)*10
    S[r0:r1, c0:c1] = np.where(land[r0:r1, c0:c1], np.maximum(S[r0:r1, c0:c1], z), 0); used += 1
print('rises laid', used)
SETS = {'coast, 1 to 20 mi': pairs(5000, (48.05,50.95,-6.95,-3.05), 1, 20, 4), 'Brest, 0.3 to 6 mi': pairs(3000, (48.2,48.45,-4.95,-4.3), 0.3, 6, 3), 'Falmouth to the Dodman': pairs(3000, (50.02,50.25,-5.22,-4.75), 0.3, 6, 3)}
for name, ps in SETS.items():
    for a, b in (('frigate-36','frigate-36'), ('cutter','lugger'), ('boat-yawl-16','smack')):
        h1, h2 = KINDS[a][0], KINDS[b][1]; n = 0; t = [0]*7
        for la, lo, lb, ob, D in ps:
            if sea_hides(D, h1) >= h2: continue
            n += 1; l = ((la-48)*1200, (lo+7)*1200, (lb-48)*1200, (ob+7)*1200)
            truth = by_level(H, 1, *l, D, h1)[0] >= h2; st = by_level(S, 1, *l, D, h1)[0] >= h2; anyland = by_level(H, 1, *l, D, h1)[0] > -1e8
            r, c, ta, tb = crossings(*l, 1); L = ((tb-ta)*(H[r,c] > 0)).sum()*D   # miles of land under the line
            rule = L >= 0.5
            for i, x in enumerate((truth, truth and not st, st and not truth, anyland and not truth, truth and L < 0.5, rule and not truth)): t[i] += bool(x)
        p = lambda x: '%.1f' % (100*x/n)
        print(f'{name}: {a} sees {b}: hidden in truth {p(t[0])}%; (a) nothing hides: wrong {p(t[0])}; (b) the view\'s stand-in: hidden and said seen {p(t[1])}, seen and said hidden {p(t[2])}; (c) any land hides: seen and said hidden {p(t[3])}; (d) half a mile of land hides: hidden and said seen {p(t[4])}, seen and said hidden {p(t[5])}')

print()
G15 = pool(H, 5)
for kind in ('headland','hill','island','rock','ledge','castle','light','church'):
    tot = none = low = 0; w = []
    for f in fs:
        if f['kind'] != kind or not f.get('height_m') or f['height_m'] <= 0: continue
        r, c = int((f['lat_deg']-48)*1200), int((f['lon_deg']+7)*1200)
        if not (4 <= r < 3596 and 4 <= c < 4796): continue
        tot += 1; m = H[r-3:r+4, c-4:c+5].max()/10
        if m == 0: none += 1; w.append((f['name'], f['height_m']))
        elif m < 0.7*f['height_m']: low += 1; w.append((f['name'], f['height_m'], round(float(m),1)))
    print(kind, tot, 'above water with a height; no 3" cell within some 300 m', none, '; the cells under 0.7 of it', low, w[:12])
# thin land: 1" pieces' ground whose 3" cell holds nothing
for b in L1.boxes:
    r0, r1 = round((b['south']+90)*3600), round((b['north']+90)*3600); c0, c1 = round((b['west']+180)*3600), round((b['east']+180)*3600)
    A = np.nan_to_num(L1.window(r0, r1, c0, c1)); ri = (np.arange(r0, r1)//3)-R0; ci = (np.arange(c0, c1)//3)-C0
    ok = (ri[:,None] >= 0) & (ri[:,None] < 3600) & (ci[None,:] >= 0) & (ci[None,:] < 4800)
    if not ok.any(): continue
    B = H[np.clip(ri,0,3599)[:,None], np.clip(ci,0,4799)[None,:]]
    lost = (A > 0) & (B == 0) & ok
    print('piece %.2f %.2f: 1" points of land %d, with no 3" cell %d (%.2f%%), the highest of those %.1f m, over 10 m %d, over 20 m %d' % (b['south'], b['west'], (A>0).sum(), lost.sum(), 100*lost.sum()/(A>0).sum(), A[lost].max() if lost.any() else 0, (A[lost]>10).sum(), (A[lost]>20).sum()))
