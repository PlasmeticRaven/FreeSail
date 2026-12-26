"""V38: a shipped day with its own sets, sailed: each set, each ship let go, and where every ship that was ever of a set is,
hour by hour and at the end. `day.py NAME HOURS [SAVE_AT_HOUR SAVE]`, or `day.py --load SAVE HOURS`. Run from a tree's root."""
import sys, time; sys.path.insert(0, ".")
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import squadrons as Q
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance
if sys.argv[1] == "--load":
    w, rep = replay.load_report(Path(sys.argv[2]), ship_factory, replay_anyway=True); print("LOADED", rep.how, [x[:300] for x in rep.words]); H = float(sys.argv[3]); at = None
else:
    sf = load_scenario(f"data/scenarios/{sys.argv[1]}.yaml"); w = make_scenario_world(sf); begin(w, sf); H = float(sys.argv[2]); at = float(sys.argv[3]) if len(sys.argv) > 3 else None
ever, lv, t0 = {}, Q.Squadron.leave, time.time()
def leave(self, world, vid, why=""): print("   LEAVES", world.clock.tick, vid, self.name, "|", why, flush=True); return lv(self, world, vid, why)
Q.Squadron.leave = leave
def where(v):
    best = min(((bearing_and_distance(v.position, p.outer_road.position)[1] / 1852, p.name) for p in w.ports.ports.values()), default=(0, "?"))
    try: sh = float(w.chart.coast_distance(v.position)[0]) / 1852
    except Exception: sh = -1
    return f"{v.position} {v.speed_kn:.1f} kn {v.state!r} done={v.done} {best[0]:.1f} nm of {best[1]}, shore {sh:.1f}, goal {v.goal!r}"
def show():
    print(f"[{w.clock.tick} {w.clock.tick/3600:.2f} h, {round(time.time()-t0)} s] sets", [(q.name, q.commander, len(q.members)) for q in w.squadrons.sets], flush=True)
    for q in w.squadrons.sets:
        for m in q.members: ever.setdefault(m, q.name)
start = w.clock.tick
while w.clock.tick - start < H * 3600:
    show(); w.run(1800); show() if False else None
    if at and w.clock.tick >= at * 3600: replay.save_to_file(w, Path(sys.argv[4])); print("SAVED", w.clock.tick); at = None
show(); last = {}
for m, q in ever.items():
    v = w.vessels.get(m); print("  END", q, m, "off the sea" if v is None else f"{v.name}: {where(v)}")
print("log", w.log.digest())
for e in list(getattr(w.log, "entries", w.log)):
    if "company" in e.text and ("convoy" in e.text or "parted" in e.text): print("  LOG", e.tick, e.text[:200])
