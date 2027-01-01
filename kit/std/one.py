"""one.py PORT fair|beam MODE [EVERY]: one of allout's games told as it goes: her place, water, head, way, his mark, and what is said"""
import sys, os, warnings, math; warnings.simplefilter('ignore'); sys.path[:0] = [os.getcwd(), os.getcwd() + '/tests']
from datetime import datetime
import test_ports as tp
from freesail.world import chart as CH
from freesail.world.ports import load_port, port_files
from freesail.world.geo import bearing_and_distance as BD
from freesail.api.session import make_world
from freesail.core.world import Scenario
k, name, mode = sys.argv[1], sys.argv[2], int(sys.argv[3]); every = int(sys.argv[4]) if len(sys.argv) > 4 else 3
C = CH.load_chart('atlantic-east'); p = load_port(port_files()[k], C); A = p.anchorage.position; O = p.outer_road.position; brg, dist = BD(A, O)
if dist < 200: brg, dist = float(p.pilot.course_out_deg), 0.0
w0 = {'fair': (brg + 180) % 360, 'beam': (brg + 90) % 360}[name]
print(k, 'from', A, 'to', O, 'bearing %.0f, %.1f miles; wind from %.0f; to_sea' % (brg, dist/1852, w0), getattr(p.pilot, 'to_sea', None) or getattr(p.pilot, 'track', None))
d = C.depth_at(A) or 0; ship = 'frigate-36' if d > 6.5 else 'topsail-schooner'
w = make_world(7, f'data/ships/{ship}.yaml', Scenario(start_time=datetime(1805, 6, 12, 9, 0), wind_from_deg=w0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={'lat_deg': A.lat_deg, 'lon_deg': A.lon_deg}, chart='atlantic-east', ports=[k], nation='denmark', ship_heading_deg=w0))
w.run(60); w.submit('let go the best bower'); w.run(300)
if mode == -4:
    w.submit('get under way')
    for _ in range(120):
        w.run(30)
        if [x for x in w.log if x.kind == 'ship.under_way']: break
tp._pilot_aboard(w, k); n0 = len(w.log); e = w.submit('let the pilot take her out'); t0 = w.clock.tick; D = w.dealings
def state(m):
    b, q = BD(A, w.position); i = D.conn_i; mk = D.conn_track[i] if D.conn and i < len(D.conn_track) else None
    s = f'{m:4d} {w.clock.ship_time:%H:%M} from A {b:3.0f} {q/1852:.2f}nm water {(C.depth_at(w.position) or 0)+w.tide_height_m:5.1f} (tide {w.tide_height_m:.1f}) head {math.degrees(w.ship.heading)%360:3.0f} way {D._way_kn():.1f} '
    if mk: mb, md = BD(w.position, mk[1]); s += f'| mark {mk[0]} {mb:.0f} {md/1852:.2f}nm'
    return s + (' ANCHORED' if w.at_anchor else '') + (f' wait {D.conn_wait}' if D.conn_wait and m % 15 == 0 else '')
goal = dist + 0.7*1852
for m in range(300 if mode == -2 else 180):
    w.run(60)
    for x in list(w.log)[n0:]:
        if x.kind.startswith(('port.', 'ship.aground', 'order', 'ground', 'helm', 'lookout.shoal', 'anchor', 'master')) or 'pilot' in x.text.lower(): print('      ', x.kind, x.text[:210])
    n0 = len(w.log)
    if m % every == 0: print(state(m))
    if w.ground.aground: print(state(m), 'AGROUND'); break
    if BD(w.position, A)[1] > goal or [x for x in w.log if x.kind == 'port.pilot_left']: print(state(m), 'OUT'); break
