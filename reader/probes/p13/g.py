import json,sys,pathlib,argparse,threading
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves,_on_watch,_barred,_held_to
from freesail.ui.console import start_world, loaded_words
from freesail.agents.remote import Desk, DeskError
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
w=frigate_world(); w.run(30); h=_held(w,WATCH,GONE)
w.run(20)
from freesail.agents.fake import call
once=[0]
def act(last,turns):
    if 'tool_results' in last: return Reply()
    once[0]+=1
    return Reply(calls=(call('submit_order',order='set the main topsail'),call('order',text='set the main topsail')))
h.model=Fake([act],loop=True); w.run(60); L=_leaves(w,h); w.run(20)
print('tools',h.model.offered_tools if hasattr(h.model,'offered_tools') else None)
print([ (e.tick,e.kind,e.actor,e.text[:100]) for e in w.log if e.kind.startswith('order')][:6])
p=tmp/'mine.json'; replay.save_to_file(w,p); print('left',L,'end',w.clock.tick, list(x.name for x in tmp.iterdir()))
for to in (20,60):
    g,_=start_world(argparse.Namespace(load=str(p),until=to,replay_anyway=False)); print('\n'.join(loaded_words(g,'mine.json')))
    said=[]; desk=Desk(threading.RLock(),lambda: g,saves_dir=tmp/'s',records_dir=tmp/'rec',say=said.append)
    def table(): return [(s['station'],s['model_name'],s['state'],s['line']) for s in desk.stations()]
    def ask(m):
        try: r=desk.station(WATCH,{'model_name':m,'door':'api'}); return {k:str(v)[:120] for k,v in r.items()}
        except DeskError as e: return ('REFUSED',e.status,e.words)
    print('TABLE',table()); print('ASK another',ask('another model')); print('ASK it',ask(GONE)); print('SAID',said)
    if to==20:
        k=len(list(g.log)); g.run(95); print('-- run on to',g.clock.tick); print('TABLE',table()); print('ASK another',ask('another model')); print('ASK it',ask(GONE))
        for e in list(g.log)[k:]: 
            if e.kind.startswith(('agent','order')) or e.actor!='world': print('  ',e.tick,e.kind,e.actor,e.text[:150])
