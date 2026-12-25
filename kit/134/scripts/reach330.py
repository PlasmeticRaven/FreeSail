"""An observer only: at every call by which a danger's reach is read, what the answer would be were a danger with a size
to reach as far as its size (extent_m) and one with none a cable, as now. Returns the old answer always. No rule moved."""
import math, sys, collections
from freesail import units
from freesail.world import chart as C
from freesail.world.geo import bearing_and_distance
W = {"now": None}                     # who is asking, set by the runner (a test's id, or None)
N = collections.Counter(); FIRST = {} # (what, asker, feature, where asked) -> count, first
# A: a danger with a size at its size, one with none at a cable as now; B: the same, one with none at half a cable
def new_reach(f, unsized=1.0): return float(f.extent_m) if float(f.extent_m) > 0.0 else unsized * units.CABLE
def ab(d, f, plus=0.0):
    if d > plus + new_reach(f): return "A+B"
    return "B" if d > plus + new_reach(f, 0.5) else ""
def _askers(depth=2, n=3):
    out = []; fr = sys._getframe(depth)
    while fr is not None and len(out) < n:
        if fr.f_code.co_name not in ("dangers_ahead", "line_passes", "danger_under", "dangers_about", "<listcomp>", "<genexpr>"): out.append(fr.f_code.co_name)
        fr = fr.f_back
    return "<".join(out[:n])
def _note(what, f, extra):
    k = (what, W["now"], f.id, _askers(3)); N[k] += 1
    if N[k] == 1: FIRST[k] = extra
_du, _lp, _da = C.Chart.danger_under, C.Chart.line_passes, C.Chart.dangers_about
def danger_under(self, pos, heading_rad, length_m, draught_m, tide_m=0.0, dangers=None):
    old = _du(self, pos, heading_rad, length_m, draught_m, tide_m, dangers)
    if old is not None:
        ds = _da(self, pos, length_m) if dangers is None else dangers
        hx, hy = math.sin(heading_rad) * 0.5 * length_m, math.cos(heading_rad) * 0.5 * length_m
        best = None; sa = sb = False
        for f in ds:
            head = f.head_above_datum_m()
            if head is None or tide_m - head >= draught_m: continue
            fx, fy = pos.offset_to(f.position)
            t = max(-1.0, min(1.0, (fx * hx + fy * hy) / max(hx * hx + hy * hy, 1e-9)))
            d = math.hypot(fx - t * hx, fy - t * hy)            # from the rock to the keel's own line
            if d <= max(float(f.extent_m), units.CABLE) and (best is None or d < best[1]): best = (f, d)
            sa = sa or d <= new_reach(f); sb = sb or d <= new_reach(f, 0.5)
        if best is not None: _note("strike stays" if sb else "STRIKE GONE B" if sa else "STRIKE GONE A+B", best[0], [round(best[1]), float(best[0].extent_m), round(pos.lat_deg, 5), round(pos.lon_deg, 5)])
    return old
def line_passes(self, a, b, within_m):
    old = _lp(self, a, b, within_m)
    for f, off, crosses in old:
        if crosses and ab(off, f): _note("line no longer crosses " + ab(off, f), f, [round(off), float(f.extent_m)])
        elif ab(off, f, within_m): _note("line no longer near " + ab(off, f, within_m), f, [round(off), float(f.extent_m)])
    return old
def dangers_about(self, pos, length_m):
    old = _da(self, pos, length_m)
    if old and sys._getframe(1).f_code.co_name in ("_dangers_for", "_least_water", "least_water", "_circle") or (old and sys._getframe(1).f_globals.get("__name__", "").endswith("regimes")):
        for f in old:
            d = bearing_and_distance(pos, f.position)[1]
            if ab(d, f, length_m): _note("berth's circle no longer fouls " + ab(d, f, length_m), f, [round(d), float(f.extent_m), round(length_m)])
    return old
C.Chart.danger_under, C.Chart.line_passes, C.Chart.dangers_about = danger_under, line_passes, dangers_about
def table(): return [[*k, n, FIRST[k]] for k, n in sorted(N.items(), key=lambda t: -t[1])]
