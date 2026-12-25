# ruff: noqa
"""A captor who passes Falmouth, and one who goes in: what the holder of the prize is told (a model at her captain's station, the player's hand on her) and the
player when she is let go for it; the same from a save by both roads. python captor.py run <pass|in> <model|hand|free> [dir]"""
import sys, shutil
from pathlib import Path
from company import start, prize
from freesail import units
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance as bd, destination, Position
import freesail.world.squadrons as Q
way,who=sys.argv[2:4]; N=units.NAUTICAL_MILE; road=Position(50.133,-5.035)
if who=="free": Q._the_land=lambda *a,**k:(False,"")  # the land's reason kept out of it, which speaks first at every port I tried
at=destination(road,170.0,(1.8 if way=="pass" else 2.4)*N)
w=start(at.lat_deg,at.lon_deg,wind=(330.0,14.0) if way=="pass" else (225.0,16.0),when="1805-06-12T10:00",run=125)
h=prize(w); road=w.dealings.ports["falmouth"].outer_road.position
if who=="hand": print("hand:",h.submit("steer north" if way=="in" else "steer east").kind,"stands aside",h.captain.aside)
print(w.world_order('ship "Deux Frères": intent carry the prize to Plymouth',"the reader").text[:100]); w.world_order('squadron "Amazon\'s company": join Deux Frères',"the reader")
w.submit("steer east" if way=="pass" else "steer north by west")
if who=="model":
    from freesail.agents import Fake, Harness, SamplingPolicy, call
    from freesail.agents.agent import captain
    from freesail.agents.model import Reply
    turns=[]
    def act(l,_):
        if "tool_results" in l: return Reply()
        turns.append((w.clock.tick,str(l.get("reason"))[:170])); return Reply(calls=(call("stand_by",until="eight bells"),))
    m=Harness(h,captain(SamplingPolicy.in_lockstep(600,"notable","urgent"),3600,world=h),Fake([act],loop=True),save=lambda *_:None); m.model_name,m.door="the fake","runner"; m.start()
def told(v,k=0): return [(e.tick,e.text) for e in prize(v).log if e.kind.startswith("prize.") and e.tick>=k]
n=0; last=None; copies=[]; given=[]
def say(o): w.submit(o); given.append((w.clock.tick,o))
for i in range(150):
    w.run(60); b,d=bd(road,w.players.position); sq=w.squadrons.commanded_by(w.players.id)
    for t in told(w)[n:]: print(f"   Amazon {d/N:.1f} miles {b:.0f} from the road, under way {not w.players.at_anchor} | HERS",t)
    n=len(told(w))
    if i==(3 if way=='in' else 6) and len(sys.argv)>4:
        D=Path(sys.argv[4]); D.mkdir(exist_ok=True); p,q=D/f"{way}-{who}.json",D/f"{way}-{who}-r.json"; replay.save_to_file(w,p); shutil.copy(p,q)
        copies=[(lambda x:(x[1].how,x[0]))(replay.load_report(f,ship_factory)) for f in (p,q)]
    if way=="in" and i%8==7 and d>0.45*N and not w.players.at_anchor: say(f"steer {(b+180)%360:.0f}")
    if way=="in" and d<0.45*N and not any("anchor" in e.text for e in list(w.log)[-40:] if e.kind=="order.accepted"): say("come to an anchor")
    if w.players.ship.extra.get("aground"): print("   the Amazon aground",w.clock.tick); break
    if w.players.at_anchor and way=="in" and i>60: break
print("PLAYER",[(e.tick,e.text) for e in w.log if e.kind=="squadron.parted"])
for how,v in copies:
    if who=='model': prize(v).agents['captain'].model=Fake([act],loop=True)
    for t,o in given:
        if t>v.clock.tick or (t==v.clock.tick): v.run(t-v.clock.tick); v.submit(o)
    v.run(w.clock.tick-v.clock.tick); print("  by",how,prize(v).captain.state,prize(v).captain.stand_in,"told the same",told(v)==told(w),"her place the same",prize(v).position==h.position)
if who=="model": print("TURNS",turns[:9])
