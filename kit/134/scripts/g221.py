"""The readers' third road (must G): let go awake, ordered to steer west over his head, asleep off
Mounts Bay, left to herself. usage: g221.py new|old ; cwd a worktree with the mend, PYTHONPATH=.:tests"""
import sys, pathlib, tempfile
import test_prize_home as T
from freesail import units
from freesail.world import captains as C, ships
from freesail.world.geo import bearing_and_distance as bd
if sys.argv[1] == "old":
    C.Captain.marks_he_steers_by = lambda self: tuple(self.legs[self.leg_i:])
    from freesail.world import brains
    brains.land_crossing = lambda *a: ""
class F:
    def mktemp(self, n): return pathlib.Path(tempfile.mkdtemp())
f = T.off_falmouth
path = (getattr(f, "__wrapped__", None) or f._get_wrapped_function())(F())
w, sq, v, cap = T._a_merchant_let_go(path)
T._told_to_steer_west(w, sq, v); T._carried_west(w, v)
print("hold until", cap.over_head_until - v.crew.clock.tick, "s on; steers by", [l.words for l in cap.marks_he_steers_by()])
T._asleep(w, v); b = v.brain
at = v.position; tot = 0
print(sys.argv[1], "asleep at %.3f %.3f" % (at.lat_deg, at.lon_deg))
for l in v.plan:
    if l[0] == "to": d = bd(at, l[1])[1]/1852; tot += d; print("   to", l[2], "%.1f miles" % d); at = l[1]
    else: print("   ", l[0])
print("   in all %.0f miles;" % tot, ships.land_crossing(w, v.position, v.plan) or "clear of the land")
berth = w.ports.ports["falmouth"].anchorage.position; t0 = w.clock.tick; ashore = 0; first = None
def seen():
    global ashore, first
    d = w.chart.depth_at(v.position)
    if d is not None and d <= 0 and bd(v.position, berth)[1] > 2*1852:
        ashore += 1; first = first or "%.3f %.3f" % (v.position.lat_deg, v.position.lon_deg)
    return b.state == "in port" and bd(v.position, berth)[1] < 2*1852
T._left_to_herself(w, v, 72, seen)
print("   in port at Falmouth after %.1f h; %d minutes of it on dry land%s" % ((w.clock.tick-t0)/3600, ashore, " from "+first if first else ""), flush=True)
