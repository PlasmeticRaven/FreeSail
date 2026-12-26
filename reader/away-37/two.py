# ruff: noqa
"""Two models with a claim on the X: her own captain away aboard us as she is taken, and our officer, her prize master, who then comes aboard us too. python two.py <directory for a save, or ->"""
import sys
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import prizes, movement
from freesail.world.movement import own_post
from tests.test_captain_away import _his_ship_and_he_away
from tests.test_ship_lost_in_the_replay import _held_by
out=sys.argv[1]
def scene():
    w,x,h=_his_ship_and_he_away("heave to"); O="officer of the watch"; ours=_held_by(w,O,"our officer"); prizes._put_master(w,w.stations.holder(O),w.own,x,{}); return w,x,h,ours
def st(t,x,h,o):
    c=x.captain; print(f"  {t:46}",tuple(int(b) for b in(c.seated,c.stand_in,c.station_paused)),"rules' captain has her" if c.commands else "-","| hers:",h.agent.state,own_post(h)[0],own_post(h)[1].name,"| ours:",o.agent.state,o.world.ship.name if hasattr(o.world,"ship") else "",own_post(o)[0],own_post(o)[1].name,flush=True)
def load(t,w,x):
    if out=="-": return
    p=Path(out)/(t+".json"); p.parent.mkdir(exist_ok=True); replay.save_to_file(w,p); g,r=replay.load_report(p,ship_factory); c=g.hulls[x.id].captain
    print("     opened:",r.how,(int(c.seated),int(c.stand_in),int(c.station_paused)),[q for q in r.words if "captain's station" in q],flush=True)
for way in("prisoner first","master first","given back"):
    print(way); w,x,h,o=scene(); st("our officer has her",x,h,o); load("has",w,x)
    him=next(p for p in w.registry.persons() if p.name==o.station.person)
    if way=="given back":
        try: prizes.master_ours_again(w,w.vessels.find("X"))
        except Exception as e: print("   ",type(e).__name__,e)
        w.run(120); st("our officer ours again",x,h,o); load("back",w,x); h.pause("t"); st("her captain paused",x,h,o); continue
    movement.put_aboard(w,him,w.own); w.run(60); st("our officer comes aboard us",x,h,o); load("both",w,x)
    a,b=(h,o) if way=="prisoner first" else (o,h)
    a.stand_down("enough",by="its own word"); w.run(60); st("the first let go",x,h,o); load("one",w,x)
    o.pause("a test") if a is h else h.pause("a test"); st("the other is told of again",x,h,o)
    b.stand_down("enough",by="its own word"); w.run(60); st("both let go",x,h,o)
