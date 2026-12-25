import time,pathlib,sys,json
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.api import viewer_coast as V, queries, viewer_ships as VS
from freesail.ui.server import Driver
for n in ("lugger-roscoff","first-action","squadron"):
    sf=load_scenario(pathlib.Path(f"data/scenarios/{n}.yaml")); w=make_scenario_world(sf); begin(w,sf); d=Driver(w)
    [w.tick() for _ in range(130)]
    t=time.time(); V.coast_view(w); a=time.time()-t
    t=time.time(); [V.coast_view(w) for _ in range(3)]; b=(time.time()-t)/3
    t=time.time(); s=d.snapshot(); c1=time.time()-t
    t=time.time(); [d.snapshot() for _ in range(20)]; c=(time.time()-t)/20
    t=time.time(); [VS.ships(w) for _ in range(20)]; e=(time.time()-t)/20
    t=time.time(); [w.tick() for _ in range(60)]; k=(time.time()-t)/60
    print(f"{n}: coast cold {a:.2f}s warm {b:.2f}s; snapshot first {c1*1e3:.0f}ms then {c*1e3:.1f}ms of which ships {e*1e3:.1f}ms ({len(s['ships'])} ships, {len(json.dumps(s['ships']))//1024} KB of {len(json.dumps(s))//1024} KB); a tick {k*1e3:.1f}ms")
