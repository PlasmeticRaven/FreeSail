# ruff: noqa
"""A ship at anchor at full detail, put to sleep and met again. left: the frigate he left at her anchor for the Fly. held: a brig whose captain's station a fake holds, anchored awake by its order; heldfar: the same anchored and weighed asleep; heldweigh: anchored asleep, weighed awake, asleep again.
python held.py <scene>... (cwd a tree)"""
import sys
from freesail.world import crews as K
from freesail.ship.parts import ground_tackle
from freesail.world.geo import bearing_and_distance as bd
def tell(v,t,p0=None):
    c=v.crew; down=[a for a in ground_tackle(c.ship).anchors if a.state.value=="down"]
    print(f"  {t:22} awake {c.awake!s:5} plan {str((v.plan or [('-',)])[0][0]):7} down {len(down)} at_anchor {c.at_anchor!s:5} sails {sum(x.is_set for x in c.ship.sails.values())} {v.speed_kn:.1f} kn done {v.done}"+(f" moved {bd(p0,v.position)[1]:.0f} m" if p0 else ""),flush=True)
def sleep(w,v): K.set_crewed(w,{"cap":0,"range_nm":4}); w.run(1); v.crew.awake and K.demote(w,v); tell(v,"put to sleep")
def wake(w,v): K.set_crewed(w,{"cap":3,"range_nm":9}); w.run(61); v.crew.awake or K.promote(w,v); tell(v,"met again")
def left():
    from tests.test_ship_changed import fly_taken_up
    w,fly,me,e=fly_taken_up(); v=w.first_hull.vessel; p=v.position; tell(v,"he has left her"); K.demote(w,v); tell(v,"put to sleep"); K.set_crewed(w,{"cap":0,"range_nm":4}); w.run(1800); tell(v,"half an hour",p); K.set_crewed(w,{"cap":3,"range_nm":9}); w.run(61); tell(v,"met again",p); w.run(1800); tell(v,"half an hour",p)
    print("     ",[x.text[:110] for x in list(v.crew.log)[-6:]])
def brig():
    from tests.test_captains import world_at
    from tests.test_held_hulls import _seat
    w=world_at(50.105,-5.03,"data/ships/frigate-36.yaml",crewed={"cap":3,"range_nm":9.0}); w.submit("set plain sail"); w.submit("heave to")
    e=w.world_order('ship: a merchant brig "P" of Britain at 50 8.2 N 5 1.6 W, bound for Plymouth, intent: bound for Plymouth'); assert e.data["result"]=="done",e.text
    w.run(61); v=w.vessels.find("P"); _,c=K.station_world(w,"P"); _seat(c); w.run(60); tell(v,"seated"); return w,v,c
def say(w,c,o):
    with w.as_hull(c): e=c.submit(o,actor="the captain")
    print("     ",o,"->",e.kind,e.text[:120])
def held():
    w,v,c=brig(); say(w,c,"round to and come to an anchor"); 
    say(w,c,"come to an anchor")
    for i in range(60):
        w.run(60)
        if c.at_anchor: break
    w.run(600); p=v.position; tell(v,"anchored awake"); sleep(w,v); w.run(1800); tell(v,"half an hour asleep",p); wake(w,v); w.run(1800); tell(v,"half an hour",p); print("     ",[x.text[:110] for x in c.log if "nchor" in x.text][-4:])
def heldfar():
    w,v,c=brig(); sleep(w,v); say(w,c,"come to an anchor"); w.run(600); p=v.position; tell(v,"asleep at anchor"); wake(w,v); w.run(900); tell(v,"quarter hour",p); sleep(w,v); w.run(600); tell(v,"asleep again",p); say(w,c,"weigh"); w.run(1200); tell(v,"weighed asleep",p); wake(w,v); w.run(900); tell(v,"quarter hour",p)
def heldweigh():
    w,v,c=brig(); sleep(w,v); say(w,c,"come to an anchor"); w.run(600); wake(w,v); w.run(300); say(w,c,"weigh anchor"); w.run(2400); p=v.position; tell(v,"weighed awake"); sleep(w,v); w.run(1200); tell(v,"asleep",p); wake(w,v); w.run(600); tell(v,"ten minutes",p)
for s in sys.argv[1:]:
    print("==",s,flush=True)
    try: globals()[s]()
    except Exception as x: import traceback; traceback.print_exc(limit=-3)
