"""V61: ahead.py's harness, more: a station held, left, sat in by the player, and held again; a master and a lookout so; take command of a ship whose captain comes later; the owner in a boat twice."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import ahead as A, json
from freesail.core import replay
from freesail.agents.seat import seat_player
from freesail.api.session import ship_factory
def game(n,f,ships=()):
    p=A.P(ships=ships)
    try: f(p)
    except Exception as e: print(n,"NOT PLAYED",type(e).__name__,str(e)[:200],p.note[:300],flush=True); return
    p.d.tick(120)
    with p.d.lock: data=json.loads(json.dumps(p.w.save())); log=p.w.log.digest(); cr={v.id:v.crew.log.digest() for v in p.w.vessels.vessels if v.crew is not None}
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: w=replay.replay(json.loads(json.dumps(data)),ship_factory,road=r); print(n,"|",r,"agrees" if w.log.digest()==log else "PARTS","" if {v.id:v.crew.log.digest() for v in w.vessels.vessels if v.crew is not None}==cr else "A SHIP'S LOG PARTS",p.note[:260] if r==replay.BY_TRANSCRIPT else "",flush=True)
        except Exception as e: print(n,"|",r,"RAISED",str(e)[:160],flush=True)
def sit(p,st,n=200):
    with p.d.lock: seat_player(p.w,st)
    p.t(n); p.order(f"stand down the {st}"); p.t(30)
def held_left_sat_held(st):
    def f(p): p.come(st); p.t(100); p.order(f"stand down the {st}"); p.t(60); sit(p,A.OFF if st=="officer" else st); p.come(st,model=A.OTHER); p.t(60)
    return f
def boat(p): p.order("go to the boat"); p.t(60); p.order("come alongside"); p.t(300)
for st in ("officer","master","lookout"): game(f"{st}: a model, left, the player, another model",held_left_sat_held(st))
for st in (A.OFF,"master","lookout"): game(f"{st}: the player, then a model",lambda p,st=st:(sit(p,st),p.come(st),p.t(60)))
def two(p): boat(p); p.come("captain"); p.t(100); p.order("stand down the captain"); p.t(60); boat(p); p.come("captain",model=A.OTHER); p.t(60)
game("the owner in a boat, a captain, left, a boat again, another captain",two)
def both(p): sit(p,A.OFF); boat(p); p.come("officer"); p.t(60); p.come("captain"); p.t(60); p.come("master"); p.t(600)
game("the player's seat, the boat, then three stations",both)
