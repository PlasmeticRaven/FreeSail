# a visiting captain's model stands down aboard us; the ship hailed; the captain home; saved by every road. And a stand-down at home, then a new model
from lib import *
from freesail.api.session import ship_factory
from freesail.core import replay as R
def logs(w): return {**{h.ship.name:[(e.tick,e.kind,e.text) for e in h.log] for h in w.hulls.values()},'director':[(e.kind,e.text) for e in D.log_of(w).entries]}
def roads(w,label):
    p=Path(tempfile.mktemp(suffix='.json')); R.save_to_file(w,p); d=json.loads(p.read_text()); a=logs(w)
    for road in('checkpoint',R.BY_TRANSCRIPT,R.BY_ACTS):
        x=R.load_report(p,ship_factory)[0] if road=='checkpoint' else R.replay(d,ship_factory,road=road); b=logs(x); bad=[k for k in a if a[k]!=b.get(k)]
        n=len(x.log); e=x.submit(HAIL); print('    ',label,road,'same' if not bad else 'DIFFERS '+str(bad),'| hailed after:',e.text[45:120] if e.kind!='order.rejected' else e.text[:100])
w=hove_to_world(); D.set_brief(w,"quiet-passage",source="the test")
for x in (CREWED.replace("49 30.2","49 30.05"),'ship "Nancy": order heave to for a watch'): assert w.world_order(x).data.get('result')=='done'
w.run(125); A=K.station_world(w,"Nancy")[1]; man=A.people.captain; st={'k':0}
def act(last,_t):
    if st['k']==0: st['k']=1; return reply("",call("submit_order",text="send the boat to the Amazon with the captain"))
    if st['k']==1 and str(man.hull)==str(w.own.id): st['k']=2; return reply("",call("stand_down",note="Nothing in hand."))
    return Reply()
h=Harness(A,captain(SamplingPolicy.in_lockstep(60,"notable","urgent"),world=A),Fake([act],loop=True),save=lambda a,b:None); h.model_name,h.door="the fake","runner"; h.start()
dh=director(w,"a watch")
def probe(l):
    if not dh.agent.standing_by: again(w,dh,"a watch")
    at=w.clock.tick; e=w.submit(HAIL); w.run(3); print(f'{l:26} {man.hull}/{man.where} released={h.agent.released} | {e.text[45:140]} | director',[(x.get('reason')[:50],(x.get('word') or '')[-250:-120]) for x in woke(dh,at)]); print('      say as:',str(D.direct(w,'say as the captain of the Nancy: "Good day."',by='the test'))[:150])
probe('at home')
for _ in range(120):
    w.run(10)
    if h.agent.released: break
probe('stood down aboard us'); roads(w,'aboard us')
e=w.submit(f'send the boat to the Nancy with {man.name}'); print(e.text[:90])
for _ in range(150):
    w.run(10)
    if man.where=='boat': probe('boat home'); break
for _ in range(150):
    w.run(10)
    if str(man.hull)==str(A.id) and man.where!='boat': break
probe('home'); roads(w,'home')
g=seat(A,captain,lambda l,t:Reply()) if 'captain' not in A.agents or A.agents['captain'].agent.released else None; w.run(5); probe('a new model seated')
