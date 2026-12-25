import json,sys,pathlib,argparse
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves,_on_watch,_barred,_held_to
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
def ld(d,road,to):
    b=dict(ANOTHER) if road==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]}))
    return replay.load_report(p,ship_factory,until_tick=to)
J=lambda w: json.loads(json.dumps(w.save()))
def case(tag,d,tos,run=120):
    for to in tos:
        for r in ROADS:
            g,rep=ld(d,r,to); seen=[(g.clock.tick,_on_watch(g))]
            for _ in range(run//10):
                g.run(10); 
                if _on_watch(g)!=seen[-1][1]: seen.append((g.clock.tick,_on_watch(g)))
            print(tag,'to',to,rep.road,'barred',_barred(g),seen,'|',[x[-150:] for x in _held_to(rep)])
# 1 seated, stood down, seated again, left for good
w=frigate_world(); h=_held(w,WATCH,GONE); w.run(40); h.door_act('stand_down','the driver stopped','the door'); w.run(40)
h.reseat(Fake([Reply()],loop=True),identity=GONE,door='runner'); w.run(40); L=_leaves(w,h); w.run(20)
print('1: stood down 40, again 80, for good',L); case('1',J(w),(20,60))
# 2 N at the station, M relieves at 80, leaves for good
w=frigate_world(); h=_held(w,WATCH,'N'); w.run(40); h.door_act('stand_down','the driver stopped','the door'); w.run(40)
h.reseat(Fake([Reply()],loop=True),identity=GONE,door='runner'); w.run(40); L=_leaves(w,h); w.run(20)
print('2: N stood down 40, M 80, for good',L); case('2',J(w),(20,60))
# 3 M held at 20, stood down, seated at ANOTHER station later, left for good from that
w=frigate_world(); h=_held(w,WATCH,GONE); w.run(40); h.door_act('stand_down','the driver stopped','the door'); w.run(40)
o=_held(w,'second officer',GONE); w.run(40); L=_leaves(w,o); w.run(20)
print('3: watch 0-40, second officer 80-',L); case('3',J(w),(20,60))
# 4 not for good, seated again
w=frigate_world(); h=_held(w,WATCH,GONE); w.run(40); h.door_act('stand_down','the driver stopped','the door'); w.run(40)
h.reseat(Fake([Reply()],loop=True),identity=GONE,door='runner'); w.run(60)
print('4: never for good'); case('4',J(w),(20,60))
