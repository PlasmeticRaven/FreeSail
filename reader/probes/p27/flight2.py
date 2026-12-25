# the model's call is long on its way: the turn of its order comes without hands AND the hands come, both before its stand-by reaches the game: what is it woken by, and what does its turn hold?  flight.py DIR SECONDS_AFTER
import sys,json,pathlib; sys.path.insert(0,'.')
from freesail.api.session import make_world
from tests.test_door_follows import WEIGHTS,_desk
from tests.test_officer import _until_sampled
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True); w=make_world(7,'data/ships/cutter.yaml'); w.run(300); desk=_desk(D,w); n='officer of the watch'; key=desk.station(n,{'model_name':WEIGHTS,'door':'api'})['key']
r=lambda t,**a: desk.reply(n,{'calls':[{'name':t,'args':a}],'key':key,'ship':''})
h=w.agents[n]; r('stand_by',until='eight bells'); w.submit('you have the deck'); _until_sampled(w,h)
for o in ('take in the mainsail','brace the yards sharp up','brace the yards sharp up','brace the yards square'): r('submit_order',text=o)
seen=False
for _ in range(1200):
    w.run(1); seen=seen or any(e.kind=='evolution.waiting' and (e.data or {}).get('told') for e in w.log)
    if w.clock.tick>=396 and [e for e in w.log if e.kind=='evolution.manned'][-1].tick>=390: break
w.run(int(sys.argv[2])); print('hands wanting, then come:',[(e.tick,e.kind) for e in w.log if (e.data or {}).get('told')],'now',w.clock.tick,'standing by',h.agent.standing_by)
r('stand_by',until='eight bells'); t=w.clock.tick; w.run(3); print([(e.tick,e.kind,e.text) for e in w.log if e.kind.startswith('agent.') and e.tick>=t],'standing by',h.agent.standing_by)
s=[x.content for x in h.turns if isinstance(x.content,dict) and x.content.get('log')][-1]; print([str(x)[:150] for x in s['log'] if 'hands' in str(x)])
for x in h.turns:
    if isinstance(x.content,dict) and x.content.get('log'): print('TURN',getattr(x,'tick',''),getattr(x,'role',''),[(l.get('tick'),l.get('kind'),l.get('text','')[:70]) for l in x.content['log'] if isinstance(l,dict)], [k for k in x.content])
