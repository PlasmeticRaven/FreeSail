"""play2.py FILE.play [--until TICK] [--from TICK]: a kept case's lines given to the World in order; from --from on, her place, water and helm every 2 minutes"""
import sys, os, json, warnings; warnings.simplefilter('ignore'); sys.path.insert(0, os.getcwd())
from pathlib import Path
import freesail.world.scenarios as Sc
from freesail.ui.console import read_standing_orders
a = sys.argv; lines = open(a[1]).read().split('\n'); scn = lines[0].split('--scenario ')[1].split()[0]; frm = int(a[a.index('--from') + 1]) if '--from' in a else 0
sf = Sc.load_scenario(Path(scn)); sd = os.environ.get('SEED');
if sd: sf.seed = int(sd)
w = Sc.make_scenario_world(sf); Sc.begin(w, sf); seen = len(w.log); every = int(os.environ.get('EVERY', '120')); ALL = os.environ.get('ALLLOG')
KEEP = ('port.pilot', 'port.conn', 'ship.aground', 'ship.afloat', 'ship.anchored', 'ship.aback', 'ship.tacked', 'ship.wore', 'ground.', 'helm.set', 'captain.', 'anchor')
def state():
    q = w.position; d = w.chart.depth_at(q); d = 99.0 if d is None else d; dy = w.ship.dyn; import math
    return f"{w.clock.tick:6d} {w.clock.ship_time:%H:%M} {q.lat_deg:.5f} {q.lon_deg:.5f} chart {d:5.1f} tide {w.tide_height_m:4.2f} under her {d + w.tide_height_m - w.ship.hull.spec.draught_m:5.1f} head {math.degrees(dy.heading) % 360:4.0f} spd {getattr(w, 'speed_kn', 0) or 0:4.1f} aground {bool(w.ground.aground)}"
def news():
    global seen
    L = w.log; m = len(L)
    for i in range(seen, m):
        e = L[i]
        if w.clock.tick >= frm and (ALL or e.kind.startswith(KEEP) or e.severity.name == 'URGENT'): print(f'     {e.tick:6d} {e.kind} [{e.actor}] {e.text[:330]}')
    seen = m
for l in lines[1:]:
    l = l.strip()
    if not l or l in ('hold', 'go'): continue
    if l.startswith('tick '):
        for _ in range(int(l.split()[1]) // 10):
            w.run(10); news()
            if w.clock.tick >= frm and w.clock.tick % every == 0: print(state())
        continue
    if l.startswith('read the standing orders from '): read_standing_orders(w, l.split(' from ')[1]); seen = len(w.log); continue
    e = w.submit(l); seen = len(w.log)
    if w.clock.tick >= frm: print(f'{w.clock.tick:6d} > {l}\n          {e.text[:300]}')
g = [e for e in w.log if e.kind == 'ship.aground']; b = [e for e in w.log if e.kind == 'ship.aback']
print('SUMMARY', state(), '| aground at', [(e.tick, e.text[29:75]) for e in g][:3], '| aback', len(b))
