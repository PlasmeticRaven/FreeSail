import json,sys,pathlib
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves,_on_watch,_barred,_held_to
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True); where=sys.argv[2]
def ld(d,road,to):
    b=dict(ANOTHER) if road==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]}))
    return replay.load_report(p,ship_factory,until_tick=to)
w=hove_to_world(); w.world_order(BRIG); w.run(61); hull=w.first_hull
if where=="x": hull=w.vessels.find("X").crew
if where=="launch": print(w.submit("go to the launch").kind); hull=w.own
h=_held(hull,WATCH,GONE); _held(w.first_hull,"second officer",STAYS); seated=w.clock.tick
w.run(70); L=_leaves(w,h); w.run(60); d=json.loads(json.dumps(w.save()))
print('##',where,'seated',seated,'left',L,'end',w.clock.tick)
for to in (seated-5,0,seated,L-1):
  for r in ROADS:
    g,rep=ld(d,r,to); n0=len(list(g.log))
    print('-- to',to,r,rep.road); print('  ',_held_to(rep))
    def st(): return [(hu.ship.name,n,x.model_name,'started' if x.started else 'NOT started',x.agent.released,type(x.model).__name__) for hu in g.hulls.values() for n,x in (hu.__dict__.get('agents') or {}).items()]
    print('   at once',st()); g.run(20); print('   20 s on',st(),'barred',_barred(g)); 
    for e in list(g.log)[n0:]:
        if e.kind.startswith('agent'): print('      ',e.tick,e.kind,e.text[:170])
    s=json.loads(json.dumps(g.save()))
    for rr in ROADS:
        g2,rep2=ld(s,rr,None); print('   next save',rr,rep2.road,'same log',g2.log.digest()==g.log.digest(),_on_watch(g2),'barred',_barred(g2),[x for x in rep2.words if 'parted' in x][:1])
