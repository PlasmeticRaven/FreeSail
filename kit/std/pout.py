"""pout.py in|out PLACE WIND HOUR DRIFT_MIN [SHIP] [KN]: the pilot given the conn; cwd the tree. One line of what became of her."""
import sys, os, warnings; warnings.simplefilter('ignore'); sys.path[:0] = [os.getcwd(), os.getcwd() + '/tests']
from datetime import datetime
import test_ports as tp
from freesail.world.geo import Position as Q, bearing_and_distance as BD
way, place, wind, hour, drift = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
ship = 'data/ships/%s.yaml' % (sys.argv[6] if len(sys.argv) > 6 else 'frigate-36'); kn = float(sys.argv[7]) if len(sys.argv) > 7 else 12.0
P = {'road': (50.1378, -5.0333), 'carrick': (50.1631, -5.0345), 'middle': (50.1631, -5.0377), 'south': (50.115, -5.034)}[place]
kw = dict(ship=ship, wind=wind, wind_kn=kn, start=datetime(1805, 6, 14, int(hour), int(hour % 1 * 60)))
if way == 'out':
    w = tp.at_anchor_in({'lat_deg': P[0], 'lon_deg': P[1]}, heading=wind, **kw)
    if drift == -4:  # the game's own `get under way`, and the pilot when she is
        w.submit('get under way')
        for _ in range(120):
            w.run(30)
            if [x for x in w.log if x.kind == 'ship.under_way']: break
        tp._pilot_aboard(w); e = w.submit('let the pilot take her out')
    elif drift == -3:  # topsails, five minutes, weigh, and the pilot as the anchor is aweigh
        w.submit('set the topsails'); w.run(300); w.submit('weigh anchor')
        for _ in range(60):
            w.run(30)
            if not w.at_anchor: break
        tp._pilot_aboard(w); e = w.submit('let the pilot take her out')
    elif drift == -2: tp._pilot_aboard(w); e = w.submit('let the pilot take her out')  # given her at anchor
    else:
        if drift == -1: w.submit('set the topsails'); w.run(300)  # as the player's third game: topsails, weigh, a quarter of an hour, the pilot
        w.submit('weigh anchor')
        for _ in range(60):
            w.run(30)
            if not w.at_anchor: break
        w.run(900 if drift == -1 else drift * 60)
        if drift >= 0: w.submit('set plain sail')
        tp._pilot_aboard(w)
        e = w.submit('let the pilot take her out')
else:
    w = tp.world_at({'lat_deg': P[0], 'lon_deg': P[1]}, heading=0.0, speed=5.0, **kw); tp._pilot_aboard(w)
    w.submit('set plain sail'); w.submit('steer north'); w.run(120); e = w.submit('let the pilot take her in')
if way == 'out' and (w.ground.aground or [x for x in w.log if x.kind == 'ship.aground']):
    print(f"{os.environ.get('V','-') or '-':3s} {way} {place:7s} frigate wind {wind:3.0f} hour {hour:4.1f} drift {drift:2d} | lost before | by {w.clock.tick//60} min"); sys.exit()
t0 = w.clock.tick; T = os.environ.get('TALK'); n = len(w.log); least = 99.0; res = None
for k in range(int(os.environ.get("MINS", "120"))):
    w.run(60); q = w.position; d = w.chart.depth_at(q); u = (99.0 if d is None else d) + w.tide_height_m - w.ship.hull.spec.draught_m; least = min(least, u)
    if T:
        for x in list(w.log)[n:]:
            if x.severity.name != 'ROUTINE' or 'pilot' in x.text.lower(): print(f'   {x.tick - t0:5d} {x.kind} {x.text[:190]}')
        n = len(w.log); import math; print(f'{(w.clock.tick - t0)//60:4d}m {q.lat_deg:.5f} {q.lon_deg:.5f} head {math.degrees(w.ship.dyn.heading)%360:3.0f} u {w.ship.dyn.u/0.5144:4.1f} chart {d:.1f} under {u:.1f}')
    if w.ground.aground: res = 'AGROUND'; break
    if way == 'out' and q.lat_deg < 50.128: res = 'out'; break
    if way == 'in' and [x for x in w.log if x.kind == 'port.pilot_berth']: res = 'berth'; break
if way == 'out' and res is None and w.position.lat_deg < 50.128: res = 'out'
if res is None: res = 'anchored' if w.at_anchor else ('no conn' if not w.dealings.conn else 'still at it')
g = [x for x in w.log if x.kind == 'ship.aground']
print(f"{os.environ.get('V','-') or '-':3s} {way} {place:7s} {sys.argv[6] if len(sys.argv)>6 else 'frigate-36'} wind {wind:3.0f} hour {hour:4.1f} drift {drift:2d} | {res:11s} at {(w.clock.tick-t0)//60:3d} min, least under her {least:4.1f} | aback {len([x for x in w.log if x.kind=='ship.aback'])} | {g[0].text[28:78] if g else ''}{'' if e.kind=='port.conn' else ' REFUSED '+e.text[45:330]}")
