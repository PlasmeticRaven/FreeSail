"""edges.py [PORT...]: every port's tracks by the chart (cwd the tree): the least water at the datum on each, where, and how far
to either side the whole line may be shifted before its least water halves. Sides are of a ship on the track as written."""
import sys, os, json, warnings; warnings.simplefilter('ignore'); sys.path.insert(0, os.getcwd())
from types import SimpleNamespace
from freesail.world import chart as CH
from freesail.world.captains import _mark
from freesail.world.ports import load_port, port_files
from freesail.world.geo import bearing_and_distance as BD, destination
C = CH.load_chart('atlantic-east'); W = SimpleNamespace(chart=C); FILES = port_files(); out = []
STEP, MOST = 10.0, 1852.0  # ten metres at a time, to a mile
def least(legs, off):
    best = None
    for a, b in legs:
        brg, d = BD(a, b)
        if off: a, b = (destination(x, (brg + (90 if off > 0 else -90)) % 360, abs(off)) for x in (a, b))
        r = C.least_depth_along(a, b)
        if r and (best is None or r[0] < best[0]): best = (r[0], r[1])
    return best
for pid in sys.argv[1:] or sorted(FILES):
    p = load_port(FILES[pid], C); O, A = p.outer_road.position, p.anchorage.position
    for which, marks in p.tracks.items():
        pts = [_mark(W, m) for m in marks]
        if any(x is None for x in pts): out.append(dict(port=pid, track=which, bad=True)); continue
        pts = [x[1] for x in pts]
        start, end = {'to_sea': (None, None), 'from_sea': (None, O), 'in': (O, A)}.get(which, (None, None))
        if start is not None and BD(start, pts[0])[1] > 50: pts.insert(0, start)
        if end is not None and BD(pts[-1], end)[1] > 50: pts.append(end)
        legs = [(a, b) for a, b in zip(pts, pts[1:]) if BD(a, b)[1] > 20]
        if not legs: continue
        L = least(legs, 0.0)
        if L is None: out.append(dict(port=pid, track=which, bad=True)); continue
        row = dict(port=pid, track=which, legs=len(legs), nm=round(sum(BD(a, b)[1] for a, b in legs) / 1852, 1), least=round(L[0], 2), at=[round(L[1].lat_deg, 5), round(L[1].lon_deg, 5)])
        row['leg'] = min(range(len(legs)), key=lambda i: (least([legs[i]], 0.0) or (9e9,))[0]) + 1
        for side, sgn in (('larboard', -1), ('starboard', 1)):
            row[side] = None
            if L[0] <= 0: row[side] = 0.0; continue
            k = STEP
            while k <= MOST:
                # each leg shifted by itself: the first to fall to half names the side
                hit = [i + 1 for i, g in enumerate(legs) if (least([g], sgn * k) or (9e9,))[0] <= L[0] / 2]
                if hit: row[side] = k; row[side + '_leg'] = hit[0]; break
                k += STEP if k < 400 else 50.0
        out.append(row); print(json.dumps(row), flush=True)
json.dump(out, open(os.environ.get('OUT', '/dev/null'), 'w'))
