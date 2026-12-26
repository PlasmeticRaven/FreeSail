"""allout.py N OF MODE: every port's pilot taking a frigate or (where she does not float) a schooner out from the anchorage, wind fair and on her beam"""
import sys, os, warnings, math; warnings.simplefilter('ignore'); sys.path[:0] = [os.getcwd(), os.getcwd() + '/tests']
from datetime import datetime
import test_ports as tp
from freesail.world import chart as CH
from freesail.world.ports import load_port, port_files
from freesail.world.geo import bearing_and_distance as BD
from freesail.api.session import make_world
from freesail.core.world import Scenario
n, of, mode = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); C = CH.load_chart('atlantic-east'); pf = port_files()
for k in sorted(pf)[n::of]:
    p = load_port(pf[k], C); A = p.anchorage.position; O = p.outer_road.position; brg, dist = BD(A, O)
    if dist < 200: brg, dist = float(p.pilot.course_out_deg), 0.0
    for name, w0 in (('fair', (brg + 180) % 360), ('beam', (brg + 90) % 360)):
        res = '?'
        try:
            d = C.depth_at(A) or 0; ship = 'frigate-36' if d > 6.5 else 'topsail-schooner'
            w = make_world(7, f'data/ships/{ship}.yaml', Scenario(start_time=datetime(1805, 6, 12, 9, 0), wind_from_deg=w0, wind_speed_kn=12.0, gustiness=0.0, variability=0.0, position={'lat_deg': A.lat_deg, 'lon_deg': A.lon_deg}, chart='atlantic-east', ports=[k], nation='denmark', ship_heading_deg=w0))
            w.run(60); w.submit('let go the best bower'); w.run(300)
            if mode == -4:
                w.submit('get under way')
                for _ in range(120):
                    w.run(30)
                    if [x for x in w.log if x.kind == 'ship.under_way']: break
            if w.ground.aground or [x for x in w.log if x.kind == 'ship.aground']: print(k, name, mode, 'lost before', flush=True); continue
            tp._pilot_aboard(w, k); e = w.submit('let the pilot take her out'); t0 = w.clock.tick; goal = dist + 0.7 * 1852
            for m in range(300 if mode == -2 else 180):
                w.run(60)
                if w.ground.aground: res = 'AGROUND'; break
                if BD(w.position, A)[1] > goal or [x for x in w.log if x.kind == 'port.pilot_left']: res = 'out'; break
            else: res = 'waits' if w.at_anchor else 'still under way'
            g = [x.text[28:70] for x in w.log if x.kind == 'ship.aground']
            print(k, name, mode, res, (w.clock.tick - t0) // 60, 'min', ship, g[:1], '' if e.kind == 'port.conn' else e.text[:120], flush=True)
        except Exception as x: print(k, name, mode, 'ERROR', type(x).__name__, str(x)[:120], flush=True)
