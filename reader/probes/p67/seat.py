"""V66: a stand-in captain in a consort and the weather: what he is woken by and how often, beside the other tree; and the observer's sun. from a tree's root."""
import sys; sys.argv=sys.argv[:1]; exec(open(__file__.replace("seat.py","logs.py")).read().split('if __name__')[0])
from freesail.agents import Harness,Reply,SamplingPolicy
from freesail.agents.agent import captain
from freesail.agents.fake import Fake
w=make(11,"1805-11-12T16:00"); w.run(60); v=w.vessels.find("Nimble"); w.follow("Nimble"); w.follow("Amazon"); seen=[]
hull=next(h for h in w.hulls.values() if h.ship.name=="Nimble")
def f(last,turns):
    t=str(last); i=t.find("'reason': "); seen.append((w.clock.tick,t[i:i+130])); return Reply()
for sev in ("notable",):
    h=Harness(hull,captain(SamplingPolicy.in_lockstep(3600,sev),world=hull),Fake([f],loop=True)); h.model_name,h.door,h.save_fn="c","runner",lambda *_:None; h.start()
w.run(4*3600); print("asked",len(seen)); [print("  ",t,x) for t,x in seen if "eather" in x or "rain" in x.lower() or "fog" in x.lower()or "sky" in x.lower()][:10]
