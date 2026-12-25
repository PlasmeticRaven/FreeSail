import json,sys,pathlib
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves,_loaded,_on_watch,_barred,_held_to
from freesail.agents.harness import leavings_on, harnesses_of
from freesail.agents.remote import *
import freesail.agents.remote as R
def _loaded(d,tmp,road,to):
    b=dict(ANOTHER) if road==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]}))
    return replay.load_report(p,ship_factory,until_tick=to)
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
J=lambda w: json.loads(json.dumps(w.save()))
where=sys.argv[2]
w=hove_to_world(); w.world_order(BRIG); w.run(61); hull=w.first_hull
if where=="x": hull=w.vessels.find("X").crew
if where=="launch": print(w.submit("go to the launch").text); hull=w.own
h=_held(hull,WATCH,GONE); _held(w.first_hull,"second officer",STAYS); seated=w.clock.tick
w.run(70); L=_leaves(w,h); w.run(60); d=J(w)
print('##',where,'seated',seated,'left',L,'end',w.clock.tick,'now',w.clock.stamp())
print('IN PLAY WHY',seating(w,'captain',GONE).why)
def rows(g):
    from types import SimpleNamespace
    class D: pass
    for n,h_,wd in R.harness_mod.all_agents(g):
        s=h_.snapshot(); print('    ROW',n,'|',h_.model_name,'|',s.get('state'),'|',s.get('words'))
for to in (([0] if len(sys.argv)>3 else []) or [seated-5,seated+40,L-1,L,None]):
  for r in ROADS:
    g,rep=_loaded(d,tmp,r,to); print('-- to',to,r,'clock',g.clock.stamp())
    if r==ROADS[0]: 
        print('  words:',*rep.words,sep='\n      '); rows(g)
        print('  WHY',seating(g,'captain',GONE).why)
    dg=g.log.digest()
    # owner asks: seat same model, another
    hu=next((x for x in g.hulls.values() if WATCH in (x.__dict__.get('agents') or {})),None)
    if hu and hu.agents[WATCH].agent.released:
        for who in (GONE,'another model'):
            try: print('  reseat',who,'->',hu.agents[WATCH].reseat(Fake([Reply()],loop=True),identity=who,door='runner'))
            except Exception as e: print('  reseat',who,'REFUSED',str(e)[:110])
    # twice over
    g.run(45); s=J(g); prev=g.log.digest()
    for k in range(3):
      for rr in ROADS:
        g2,rep2=_loaded(s,tmp,rr,None)
        n=sum(1 for _,hh in harnesses_of(g2) for l in leavings_on(hh) if l.final)+len(g2.leavings_kept or [])
        ok=g2.log.digest()==prev and [x.log.digest() for x in g2.hulls.values()]==[x.log.digest() for x in g.hulls.values()]
        same=seating(g2,'captain',GONE).why==seating(g,'captain',GONE).why
        if not ok or not same or n!=1 or not _barred(g2) or _on_watch(g2)!=_on_watch(g): print('   !! gen',k,rr,ok,same,n,_on_watch(g2),rep2.words)
      s=J(g2); 
    # early load of the later save
    if to not in (None,0):
        g3,rep3=_loaded(s,tmp,r,to-1); print('  the later save at',to-1,'barred',_barred(g3),_on_watch(g3),_held_to(rep3)); 
