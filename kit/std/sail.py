"""sail.py SCENARIO SEED HOURS [TICK:ORDER ...]: a scenario played on under its orders; her track each minute, and the first grounding. cwd the tree"""
import sys, os, json, warnings; warnings.simplefilter('ignore'); sys.path.insert(0, os.getcwd())
from pathlib import Path
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario(Path('data/scenarios') / (sys.argv[1] + '.yaml')); seed = int(sys.argv[2]); hours = float(sys.argv[3])
orders = sorted(((int(a.split(':', 1)[0]), a.split(':', 1)[1]) for a in sys.argv[4:]))
import inspect
kw = {'seed': seed} if 'seed' in inspect.signature(make_scenario_world).parameters else {}
if not kw: sf.seed = seed
w = make_scenario_world(sf, **kw); begin(w, sf); n = 0; trk = []; first = None; off = None
def at():
    d = w.chart.depth_at(w.position); return (d if d is not None else 99.0)
while w.clock.tick < hours * 3600:
    while orders and orders[0][0] <= w.clock.tick:
        t, o = orders.pop(0); e = w.submit(o); print(f'  [{w.clock.tick//60}m] > {o}: {e.text[:200]}')
    w.run(10); q = w.position; d = at()
    if w.clock.tick % 60 == 0: trk.append((w.clock.tick // 60, round(q.lat_deg, 5), round(q.lon_deg, 5), round(d, 1), round(w.tide_height_m, 2), round(d + w.tide_height_m - w.ship.hull.spec.draught_m, 1), round(w.heading_deg) if hasattr(w, 'heading_deg') else None))
    g = bool(w.ground.aground)
    if g and first is None: first = (w.clock.tick, round(q.lat_deg, 5), round(q.lon_deg, 5), round(d, 2), round(w.tide_height_m, 2), round(w.ship.hull.spec.draught_m, 2))
    if first and not g and off is None: off = w.clock.tick
L = [e for e in w.log]
print(json.dumps({'scenario': sys.argv[1], 'seed': seed, 'aground': first, 'off': off, 'end': trk[-1], 'track': trk if '--track' in os.environ.get('ARGS', '') else None}))
if os.environ.get('LOG'):
    for e in L:
        if e.kind in ('captain.state', 'captain.plan') or 'aground' in e.kind or 'taken the ground' in e.text or 'shaping' in e.text or 'Tacked' in e.text or 'aback' in e.text or 'irons' in e.text or 'putting her about' in e.text: print('   ', e.tick // 60, e.kind, '|', e.text[:210])
