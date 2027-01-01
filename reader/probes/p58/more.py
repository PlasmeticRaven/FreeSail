"""V54, the other ways in: the player's seat at each station, and a captain's seat after the owner's orders. Uses ahead.py."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0])
import ahead as A, json
from pathlib import Path
from freesail.core import replay
from freesail.agents.seat import seat_player
from freesail.api.session import ship_factory
def game(n,f,ships=()):
    p=A.P(ships=ships)
    try: f(p)
    except Exception as e: print(n,"NOT PLAYED",type(e).__name__,str(e)[:200],p.note[:300],flush=True); return
    p.d.tick(60)
    with p.d.lock: data=json.loads(json.dumps(p.w.save())); log=[(e.tick,e.kind,e.text) for e in p.w.log.all()]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: w=replay.replay(json.loads(json.dumps(data)),ship_factory,road=r); print(n,r,"agrees" if [(e.tick,e.kind,e.text) for e in w.log.all()]==log else "PARTS",p.note[:200] if r==replay.BY_TRANSCRIPT else "",flush=True)
        except Exception as e: print(n,r,"RAISED",str(e)[:120],flush=True)
def sat(st,then):
    def f(p):
        with p.d.lock: seat_player(p.w,st)
        p.t(200); p.order(f"stand down the {st}"); p.t(30); p.come(then)
    return f
def orders(*o,then="captain",dt=60):
    def f(p):
        for x in o: p.order(x); p.t(dt)
        p.come(then)
    return f
for st,then in (("master","master"),("lookout","lookout"),("officer of the watch","master")): game(f"player sat {st}, then a model {then}",sat(st,then))
game("the owner's ordinary orders, then a captain",orders("steer south","make sail","heave the log","beat to quarters","secure","where am I","officer, take the deck","call the master"))
game("the launch towing her, then a captain",orders("tow her with the boat to the NE","the boat alongside"))
