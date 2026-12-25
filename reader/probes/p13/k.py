import json,sys,pathlib
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _leaves,_on_watch,_barred,_held_to
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
w=frigate_world(); w.run(30)
h=Harness(w,make_station(w,'captain',SamplingPolicy.in_lockstep(30,'urgent')),Fake([Reply()],loop=True)); h.model_name=GONE; h.door='runner'; h.save_fn=lambda *_:None; h.start(); w.run(20)
done=[0]
def act(last,turns):
    if 'tool_results' in last or done[0]: return Reply()
    done[0]=1; return Reply(calls=(call('submit_order',text='set the main topsail'),))
h.model=Fake([act],loop=True); w.run(60)
print([(e.tick,e.kind,e.actor,e.text[:120]) for e in w.log if e.kind.startswith('order')])
L=_leaves(w,h); w.run(20); d=json.loads(json.dumps(w.save())); p=tmp/'g.json'; p.write_text(json.dumps(d))
g,rep=replay.load_report(p,ship_factory,until_tick=20); k=len(list(g.log)); print(_held_to(rep)); g.run(120)
for e in list(g.log)[k:]:
    if e.kind.startswith(('agent','order')): print(' ',e.tick,e.kind,e.actor,e.text[:170])
