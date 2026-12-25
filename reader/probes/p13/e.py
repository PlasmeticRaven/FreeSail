# from before the seating, run on past the old leaving; what the recorded model does
import json,sys,pathlib
sys.path.insert(0,'.')
try:
    from tests.test_leaving_for_good_holds import *
    from tests.test_leaving_for_good_holds import _held,_leaves,_on_watch,_barred,_held_to
except ImportError:
    from h_old import *
    from h_old import _held,_leaves,_on_watch,_barred,_held_to
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
w=frigate_world(); w.run(30); h=_held(w,WATCH,GONE); w.run(70); 
n=[0]
def act(last,turns):
    n[0]+=1
    return Reply() if 'tool_results' in last else Reply(calls=(call('order',text='set the fore topsail') if False else call('journal',note='note %d'%n[0]),))
h.model=Fake([act],loop=True); w.run(65); L=_leaves(w,h); w.run(20)
d=json.loads(json.dumps(w.save())); p=tmp/'g.json'; p.write_text(json.dumps(d))
print('seated 30 left',L,'end',w.clock.tick)
for to in (20,):
    g,rep=replay.load_report(p,ship_factory,until_tick=to); print(rep.road,_held_to(rep)); k=len(list(g.log))
    g.submit('double-reef the topsails')  # another game from here
    for _ in range(3):
        g.run(70); print(g.clock.tick,_on_watch(g),'barred',_barred(g),[(x.model_name,x.agent.state,x.started,len(x.journal.entries)) for x in g.agents.values()])
    for e in list(g.log)[k:]:
        if e.kind.startswith(('agent','order')) : print('  ',e.tick,e.kind,e.actor,e.text[:200])
