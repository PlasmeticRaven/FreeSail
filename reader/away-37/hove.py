# ruff: noqa
"""She is hove to by her captain's own order, and he goes aboard us: hour by hour, near and far. python hove.py <hours> [near|far]: 'far' as our ship sails on; 'near' keeps every ship awake"""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
from freesail.agents import tools
N=units.NAUTICAL_MILE; hours=int(sys.argv[1]); how=sys.argv[2]
w,x,h=A._his_ship_and_he_away("heave to"); c=x.captain; at=x.position; road=x.dealings.ports["falmouth"].outer_road.position if x.dealings.ports else None
if how=="near": w.scenario.crewed={"range_nm":200.0}
if how=="far": w.submit("fill away"); w.submit("steer west")
last=None
for i in range(hours*6):
    w.run(600); v=x.vessel; k=(x.awake,x.ship.extra.get("hove_to") is not None,(v.plan or [("-",)])[0][0],c.state,(c.seated,c.stand_in),v.brain.state)
    if k!=last or i%36==35: print(f"  {(i+1)/6:5.1f} h apart {bd(w.position,x.position)[1]/N:5.1f} from where he left her {bd(at,x.position)[1]/N:5.1f} | awake {k[0]} hove to {k[1]} far plan {[str(p)[:40] for p in (v.plan or [])][:2]} captain {k[3]} marks {k[4]} far {k[5]} speed {v.speed_kn:.1f}",flush=True); last=k
print("  can he go home?",w.submit(f"send the boat to the X with {x.people.captain.name}").text[:200])
