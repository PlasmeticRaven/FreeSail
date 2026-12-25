"""Whether a clear track at Falmouth reaches the cutter of dispatches-falmouth: the legs her captain lays in her first hour, and what each crosses."""
import sys, os; sys.path[:0]=[os.getcwd()]
from freesail.world.scenarios import load_scenario, make_scenario_world, begin
sf=load_scenario("data/scenarios/dispatches-falmouth.yaml"); w=make_scenario_world(sf, seed=int(sys.argv[1])); begin(w,sf)
print("tracks", w.ports.ports["falmouth"].tracks)
seen=None
for m in range(int(sys.argv[2])):
    w.run(60)
    c=getattr(w.ship,"crew",None) or getattr(w,"captain",None)
    cap=getattr(w,"captain",None) or getattr(w.ship,"captain",None)
    legs=getattr(cap,"legs",None)
    if legs:
        now=[(l.words if hasattr(l,"words") else str(l))[:60] for l in legs[:4]]
        if now!=seen: print(w.clock.tick, cap.state, now); seen=now
    if w.ground.aground: print("AGROUND", w.clock.tick, w.ground.grounded.bottom); break
for e in w.log.events if hasattr(w.log,"events") else w.log:
    if "crosses" in e.text: print(e.tick, e.text[:220])
