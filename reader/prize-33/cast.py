# ruff: noqa
"""An officer, a scripted model with the deck, orders a cast and stands by for it; the captain orders the anchor. What he is told and when; and a save
made before the anchor is ordered, and one after he is woken, by both roads. python cast.py <dir> "<cast>" "<until>" "<anchor>" [officer|captain] """
import sys, shutil
from pathlib import Path
from datetime import datetime
from freesail.api.session import make_world, ship_factory
from freesail.core.world import Scenario
from freesail.core import replay
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import officer
from freesail.agents.model import Reply
O="officer of the watch"; d=Path(sys.argv[1]); d.mkdir(exist_ok=True); cast,until,anchor=sys.argv[2:5]
sc=Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=0.0,wind_speed_kn=10.0,gustiness=0.0,variability=0.0,position=dict(lat_deg=50.105,lon_deg=-5.035),region="channel-west",ship_heading_deg=100.0,ship_speed_kn=3.0)
w=make_world(7,"data/ships/merchant-brig.yaml",sc)
def mind(seen,first):
    def act(last,_):
        if "tool_results" in last: return Reply()
        seen.append((w.clock.tick,str(last.get("reason"))[:190],[(str(e.get("severity")),str(e.get("text"))[:110]) for e in (last.get("log") or []) if "wanted for the anchor" in str(e.get("text"))],[str(x)[:230] for x in (last.get("notices") or [])][:2]))
        if str(last.get("reason")).startswith("the deck, given") and first: return Reply(calls=(call("submit_order",text=cast),call("stand_by",until=until)))
        return Reply(calls=(call("stand_by",until="eight bells"),))
    return act
seen=[]; h=Harness(w,officer(SamplingPolicy.in_lockstep(300,"notable","urgent"),world=w),Fake([mind(seen,True)],loop=True),save=lambda *_:None); h.model_name,h.door="the fake","runner"; h.start()
w.run(5); w.submit("you have the deck"); w.submit("brace sharp up"); w.run(20)
def st(a): return (a.agent.state,a.agent.stand_by.words if a.agent.stand_by else None,a.agent.has_deck)
def both(name):
    p,q=d/f"{name}.json",d/f"{name}-r.json"; replay.save_to_file(w,p); shutil.copy(p,q); out=[]
    for f in (p,q): v,r=replay.load_report(f,ship_factory); out.append((r.how,v))
    return out
before=both("before"); print("waiting",st(h),"| loaded",[(how,st(v.agents[O]),v.log.digest()==w.log.digest()) for how,v in before])
def go(v,a,s):
    n=len(v.log); e=v.submit(anchor); v.run(400); return [(x.tick,x.severity.value,x.text[:150]) for x in list(v.log)[n:] if x.kind in("work.belayed","agent.resumed","sounding") and ("wanted" in x.text or x.kind!="work.belayed")]
for how,v in before:   # the loaded game goes on: another scripted model taken at the station by its own door
    a=v.agents[O]; s=[]; a.model=Fake([mind(s,False)],loop=True)
    if a.agent.paused: v.submit("resume the officer of the watch")
    print("  loaded by",how,st(a),go(v,a,s),st(a))
print("PLAY",go(w,h,seen),st(h)); [print("   turn",t) for t in seen[1:5]]
print("after",[(how,st(v.agents[O]),v.log.digest()==w.log.digest()) for how,v in both("after")])
