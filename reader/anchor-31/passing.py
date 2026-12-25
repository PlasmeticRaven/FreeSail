# ruff: noqa
"""The captor stands past Falmouth's road without going in, the prize bound for Plymouth: what is said, and when.
python passing.py run <miles off the road> <bearing from it> <course> [held]"""
import sys
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd, destination, Position
import freesail.world.squadrons as Q
N=units.NAUTICAL_MILE; off,brg,course=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
road=Position(50.133,-5.035); at=destination(road,brg,off*N)
w=start(at.lat_deg,at.lon_deg,wind=(330.0,14.0),when="1805-06-12T10:00"); h=prize(w); road=w.dealings.ports["falmouth"].outer_road.position
print(w.world_order('ship "Deux Frères": intent carry the prize to Plymouth',"the reader").text[:140])
print(w.world_order('squadron "Amazon\'s company": join Deux Frères',"the reader").text[:140])
print(w.submit(f"steer {course}").text[:120])
if "held" in sys.argv:
    from freesail.agents import Fake, Harness, SamplingPolicy, call
    from freesail.agents.agent import captain
    from freesail.agents.model import Reply
    m=Harness(h,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=h),Fake([lambda l,_: Reply() if "tool_results" in l else Reply(calls=(call("stand_by",until="eight bells"),))],loop=True),save=lambda *_:None); m.model_name,m.door="the fake","runner"; m.start()
n0,n1=len(w.log),len(h.log); 
for i in range(100):
    w.run(60)
    for e in w.log[n0:]:
        if e.kind.startswith(("squadron","prize.")): print(w.clock.tick,"PLAYER",e.text)
    for e in h.log[n1:]:
        if e.kind.startswith("prize."): print(w.clock.tick,"HERS",e.text)
    n0,n1=len(w.log),len(h.log)
    if i%10==0:
        b,d=bd(road,w.players.position); print(f"   {w.clock.tick}: Amazon {d/N:.1f} miles {b:.0f} from the road, land by the prize's account {Q._sea_room_nm(w,h.navigation.account_now()):.1f}, prize {h.captain.intent_words}, in set {str(h.id) in w.squadrons.commanded_by(w.players.id).members}",flush=True)
