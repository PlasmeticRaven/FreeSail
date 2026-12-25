import json,sys,pathlib
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves,_on_watch,_barred,_held_to
p=pathlib.Path(sys.argv[1]); p.mkdir(exist_ok=True,parents=True); p=p/'g.json'
w=hove_to_world(); w.world_order(BRIG); w.run(61); hull=w.vessels.find('X').crew
h=_held(hull,WATCH,GONE); w.run(40); h.door_act('stand_down','the driver stopped','the door'); w.run(40)
h.reseat(Fake([Reply()],loop=True),identity=GONE,door='runner'); w.run(40); L=_leaves(w,h); w.run(10)
p.write_text(json.dumps(w.save())); print('X: seated 61, down 101, again 141, left',L)
g,rep=replay.load_report(p,ship_factory,until_tick=120); print(rep.road,_held_to(rep),_on_watch(g))
for _ in range(9):
    g.run(10); print(g.clock.tick,_on_watch(g),end=' ')
