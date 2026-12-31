"""What a look costs today, by the number of ships about: the captains' (`strangers_of`) and the lookout's (`in_sight`), and the walk's added. Scratch."""
import sys, os, time, math, copy
os.chdir('/KIT/apply'); sys.path[:0] = ['/home/user/wt-kit/kit/pace', '../sight']
import scene
w = scene.build('convoy'); V = w.vessels; vs = [v for v in V.vessels if not v.done]; VIS = getattr(w.conditions, 'visibility_nm', 12.0); print('vessels', len(vs), w.daylight, VIS)
v = next(x for x in vs if getattr(x, 'brain', None) is not None)
def best(f, n=200):
    b = 9e9
    for _ in range(5):
        t = time.perf_counter()
        for _ in range(n): r = f()
        b = min(b, time.perf_counter()-t)
    return 1e6*b/n, r
a, s = best(lambda: V.strangers_of(w, v, set())); print(f'strangers_of: {a:.1f} us for {len(s)} in sight of {len(vs)-1}: {a/max(1,len(s)):.1f} us each')
a, s = best(lambda: V.in_sight(w.position, 35.9, VIS, 'day')); print(f'in_sight of vessels: {a:.1f} us for {len(s)}: {a/max(1,len(s)):.1f} us each')
from freesail.world import brains
a, s = best(lambda: brains.perceive_vessel(w, v, v.brain), 50); print(f'perceive_vessel whole: {a:.0f} us'); a, s = best(lambda: v.brain.tick(), 1); print(f'a captain\'s minute: {a:.0f} us')
c = w.lookout.chart; from freesail.world.geo import Position
for n, p in (('off the Lizard', w.position), ('Falmouth road', Position(50.147,-5.03)), ('off Plymouth', Position(50.30,-4.15))):
    a, s = best(lambda: c.in_sight(p, 35.9, 15.0, 'day', w.clock.ship_time), 50); print(f'the lookout\'s features {n}: {a:.0f} us, {len(s)} in sight')
t = time.perf_counter(); w.run(600); d = time.perf_counter()-t; print(f'the world: {1e6*d/600:.0f} us a tick, {1e3*d/10:.1f} ms a ship\'s minute')
