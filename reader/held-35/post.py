# ruff: noqa
"""Of an opened save: each harness, its home and the post this build reads of it; and then the prize's captain sent back to her: has he her again? python post.py <save>"""
import sys
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents.harness import harnesses_of
from freesail.world.movement import own_post
w,r=replay.load_report(sys.argv[1],ship_factory,replay_anyway=True)
def show(t):
    for hull,h in harnesses_of(w):
        s,p=own_post(h); print(t,hull.ship.name,"| station",h.station.name,"| home",(h._home[0],h._home[1].name) if h._home else None,"| post",s,p.name,"|",h.agent.state,"deck",h.agent.has_deck)
    x=next(h for h in w.hulls.values() if h.ship.name=="X"); print(t,"X: seated,stand_in",x.captain.seated,x.captain.stand_in,"commands",x.captain.commands,"holder",getattr(x.stations.holder("captain"),"name",None)); return x
print(r.how,[t for t in r.words if "nobody" in t]); x=show("opened"); us=w.first_hull
man=x.stations.holder("captain") or x.people.captain
e=us.submit(f"send the boat to the X with {man.name}"); print("back:",e.kind,e.text[:140])
for _ in range(90):
    w.run(60)
    if str(man.hull)==str(x.id) and not us.dealings.boat.away: break
show("back in her")
