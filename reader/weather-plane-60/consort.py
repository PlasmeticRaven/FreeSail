# ruff: noqa
"""(3) A consort in rain with a mile's sight, we in clear weather, the edge between: who sees whom, what each deck is told, what her captain judges by; then a hull asleep that wakes; and a save of it by every road."""
import sys,json
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import tests.test_pinned_sky as P
from tests.test_crews import world_at
from freesail.world.geo import destination
from freesail.world.ships import vessel_from_spec
from freesail.world import crews
miles=float(sys.argv[1]) if len(sys.argv)>1 else 7
w=world_at(49.5,-5.5,climatology=True); w.submit("set plain sail"); w.submit("heave to"); P._rain_east_of(w,miles*1.852/2)
w.vessels.serial+=1; b=w.vessels.add(vessel_from_spec(w,{"description":"merchant brig","name":"Betsey","nation":"britain","position":destination(w.position,90.0,miles*1852.0),"goal":"bound for Falmouth","intent":"bound for Falmouth"},w.vessels.serial))
w.follow("Betsey"); w.follow("the ship"); w.run(600)
us=w.first_hull; her=b.crew
def show(n):
    print(f"== {n}: followed {w.followed} her hull awake {her.awake}"); 
    for name,h in (("we",us),("she",her)): print(f"   {name}: {h.conditions.weather}, {h.conditions.visibility}; sails seen {[ (s.seen_as,round(s.distance_m/1852,1)) for s in h.lookout.sightings if s.seen_as=='sail']}; last of the lookout {[e.text[:90] for e in h.log if e.kind.startswith('lookout')][-2:]}; weather's lines {[e.text[:60] for e in h.log if e.kind.startswith('weather')][-2:]}")
    print("   strangers her captain may judge by:",[x.name if hasattr(x,'name') else x for x in w.vessels.strangers_of(w,b,set())])
show("seven miles apart"); 
if her.awake: crews.demote(w,b)
w.run(1800); show("half an hour, she asleep or as the switch has her")
if not her.awake: crews.promote(w,b)
w.run(120); show("waked")
w.follow("Betsey"); w.run(120); show("followed (the eye goes to her)"); w.follow("the ship"); w.run(120); show("back to us")
