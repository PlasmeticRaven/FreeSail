"""Many ships with a coast between: every ship looks at every other within her horizon each minute; what the walk adds, and what is kept of it. Scratch."""
exec(open('cost.py').read().split("LV = {")[0]); from walk import Sight
from freesail.world.ships import eye_height_m, rig_height_m
import tracemalloc
KINDS = {n: (eye_height_m(f'../apply/data/ships/{n}.yaml'), rig_height_m(f'../apply/data/ships/{n}.yaml')) for n in ('frigate-36','merchant-brig','cutter','lugger','smack','seventy-four')}
exec(open('acc2.py').read().split("SETS =")[0].split("print({k")[1].split('\n',1)[1].split("BOX = ")[0])
exec("def near_land" + open('acc2.py').read().split("def near_land")[1].split("def pairs")[0])
near = pool((H > 0).astype(np.uint16), 20) > 0
Hp = np.zeros((3648, 4864), np.uint16); Hp[:3600,:4800] = H; G = [(32, pool(Hp,32)), (4, pool(Hp,4))]
for name, box in (('the whole region, near its coasts', (48.05,50.95,-6.95,-3.05)), ('a fleet and its trade in 40 miles by 30 about the Lizard and Falmouth', (49.8,50.3,-5.8,-4.75))):
    for N in (10, 50, 200):
        s_, n_, w_, e_ = box; ships = []
        while len(ships) < N:
            la, lo = rng.uniform(s_, n_), rng.uniform(w_, e_)
            if near_land((la-48)*1200, (lo+7)*1200, 6) and sea(la, lo): ships.append((la, lo, *rng.choice(list(KINDS.values())), rng.uniform(0, 6.28)))
        S = Sight(H, G, value); far = lines = hid = 0; both = {}
        def look(ships):
            global far, lines, hid
            ans = {}; far = lines = hid = 0
            for i, (a, b, eye, _, _) in enumerate(ships):
                cs = math.cos(math.radians(a))
                for j, (c, d, _, head, _) in enumerate(ships):
                    if i == j: continue
                    D = 60*math.hypot(c-a, (d-b)*cs)
                    if D > 15 or D > 2.08*(math.sqrt(eye)+math.sqrt(head)): far += 1; continue
                    lines += 1; x = S.hides((a-48)*1200, (b+7)*1200, (c-48)*1200, (d+7)*1200, D, eye, head) >= head; ans[i, j] = x; hid += x
            return ans
        t = time.perf_counter(); A = look(ships); first = time.perf_counter()-t; tiles = len(L2._cache)
        t = time.perf_counter(); look(ships); again = time.perf_counter()-t
        S0 = S.hides; S.hides = lambda *a: 0.0; t = time.perf_counter(); look(ships); bare = time.perf_counter()-t; S.hides = S0
        moved = [(a+0.1*math.cos(h)/60, b+0.1*math.sin(h)/60/math.cos(math.radians(a)), e, m, h) for a, b, e, m, h in ships]   # a minute at six knots
        B = look(moved); ch = sum(A[k] != B[k] for k in A if k in B)
        look(ships)
        print(f'{name}: {N} ships: {N*(N-1)} pairs a minute, {lines} within 15 miles and the horizon, {hid} hidden ({100*hid/max(1,lines):.0f}%); the lines {1e3*(again-bare):.2f} ms a minute ({1e6*(again-bare)/max(1,lines):.1f} us each); answers changed a minute later {ch} of {len(A)}')
