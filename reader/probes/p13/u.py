import json,sys,pathlib,threading
sys.path.insert(0,'.')
import pytest
from tests.test_leaving_in_a_broken_second import *
from tests.test_leaving_in_a_broken_second import _held
from freesail.agents.remote import Desk,DeskError
from freesail.agents.harness import all_agents
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
def broken(way):
    w=frigate_world(); h=_held(w,'second officer',every=30); w.run(29); h.model=Fake([WAYS[way]],loop=True); whole=World._second; real=h.door_act; f=[0]
    def cannot(*a,**k):
        if f[0]: raise RuntimeError(FAILS)
        return real(*a,**k)
    def breaks(self): whole(self); f[0]=1; raise Broken(SAID)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(World,'_second',breaks); m.setattr(h,'door_act',cannot); tick_breaks(w)
    return w,h
def ld(d,to=None): p=tmp/'g.json'; p.write_text(json.dumps(d)); return replay.load_report(p,ship_factory,until_tick=to)
J=lambda g: json.loads(json.dumps(g.save()))
w,h=broken('for good'); print([l for l in w.fault.trace.split('\n') if 'could not be made again' in l]); print('station words to player:',w.fault.lines)
g,_=ld(J(w)); desk=Desk(threading.RLock(),lambda:g,saves_dir=tmp/'s',records_dir=tmp/'r',say=lambda x:None)
def ask(m):
    try: return desk.station('second officer',{'model_name':m,'door':'api'})['phase']
    except DeskError as e: return e.words[:200]
print('table',[x['line'] for x in desk.stations()]); print('another',ask('another')); g.run(1)
e=g.submit('stand down the second officer'); print('owner stands it down:',e.kind,e.text[:200]); print('table',[x['line'] for x in desk.stations()]); print('another',ask('another')); print('itself',ask(h.model_name)[:200])
w,h=broken('by the token'); g,_=ld(J(w))
for k in range(2):
    s=seating(g,'captain',h.model_name); print('asked again?',s.ask_again,type(s.left_harness).__name__)
    if s.ask_again: s.left_harness.door_act('asked',h.model_name,'yes')
    s=seating(g,'captain',h.model_name); print('  after a yes',s.ok,s.ask_again); g.run(5); g,_=ld(J(g))
