# ruff: noqa
"""Can an order move a ship's place and leave her far plan at `anchor`? The Raven, far (as the tender is shipped), at anchor. python plan.py (cwd a tree)"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.world import crews as K
from freesail.ship.parts import ground_tackle
from freesail.world.geo import bearing_and_distance as bd
for name,orders in {"heave to, fill":["heave to","fill away"],"heave to, weigh":["heave to","weigh anchor"],"steer, heave to, fill":["steer south","heave to","fill away"],"weigh, heave to, fill":["weigh anchor","heave to","fill away"],"tack":["tack","carry on"]}.items():
    w=scenario_world(R/"data/scenarios/tender.yaml",60); v=w.vessels.find("Raven"); p0=v.position; print("==",name)
    def tell(t):
        c=v.crew; print(f"   {t:16} plan {str((v.plan or [('-',)])[0])[:34]:34} put by {str(v.saved_plan)[:26]:26} moved {bd(p0,v.position)[1]/1852:.2f} nm {v.speed_kn:.1f} kn done {v.done}"+(f" down {sum(a.state.value=='down' for a in ground_tackle(c.ship).anchors)} at_anchor {c.at_anchor} depth {c.chart.depth_at(c.position)}" if c else ""),flush=True)
    for o in orders:
        e=w.world_order(f'ship "Raven": order {o}'); print("     ",o,"->",e.data.get("result"),e.text[-150:]); w.run(3600); tell("an hour on")
    if v.done or w.vessels.find("Raven") is None: continue
    K.set_crewed(w,{"cap":2,"range_nm":40}); w.run(61); tell("met"); e=w.world_order('ship "Raven": order heave to'); print("      heave to ->",e.data.get("result"),e.text[-150:]); 
