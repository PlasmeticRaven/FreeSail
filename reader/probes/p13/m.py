# consent leavers, never-consented, client gone, twice over; a day later; T in the later save
import json,sys,pathlib
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves,_on_watch,_barred,_held_to
from freesail.agents.harness import harnesses_of, leavings_on, CONSENT_FINAL_KIND
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
J=lambda w: json.loads(json.dumps(w.save()))
def ld(d,road,to):
    b=dict(ANOTHER) if road==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]})); return replay.load_report(p,ship_factory,until_tick=to)
def bars(g): return (sum(1 for _,h in harnesses_of(g) for l in leavings_on(h) if l.final),len(g.leavings_kept or []),sum(1 for e in g.inputs if (e.get('line') or {}).get('kind')==CONSENT_FINAL_KIND))
print('A consent question leaver, saves over saves')
w=frigate_world(); _held(w,'second officer',STAYS); w.run(90); record_final_at_consent(w,WATCH,GONE,'the opt_out tool','No.'); w.run(30); d=J(w)
for r in ROADS:
    s,to=d,45
    for gen in range(4):
        g,rep=ld(s,r,to); print(r,'gen',gen,'to',to,'bars(station,kept,line)',bars(g),_barred(g),_held_to(rep)); 
        if gen==0: print('   log line:',[(e.tick,e.text) for e in g.log if e.kind==CONSENT_FINAL_KIND] )
        g.run(20); s=J(g)
        for rr in ROADS:
            g2,_=ld(s,rr,None); assert g2.log.digest()==g.log.digest() and bars(g2)==bars(g) and _barred(g2),(rr,gen,bars(g2))
        to=[None,50,40,30][gen]
print('B not for good / client gone / nobody')
for how in ('client gone','stand down','never'):
    w=frigate_world(); h=_held(w,WATCH,GONE); w.run(50)
    if how=='client gone': h.door_act('leave','its client went away','the door') if False else h._release('its client is gone')
    if how=='stand down': h.door_act('stand_down','the driver stopped','the door')
    w.run(60); d=J(w)
    for r in ROADS:
        g,rep=ld(d,r,45); print(how,r,_on_watch(g),_barred(g),_held_to(rep),bars(g))
