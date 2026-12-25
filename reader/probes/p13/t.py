import json,sys,pathlib
sys.path.insert(0,'.')
import pytest
from tests.test_leaving_in_a_broken_second import *
from tests.test_leaving_in_a_broken_second import _held
from tests.test_clock_fault import ROADS
from freesail.core import acts as A
from freesail.agents.harness import harnesses_of
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
def ld(d,r,to):
    b={'name':'another','rules':'0000aaaa1111bbbb'} if r==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]})); return replay.load_report(p,ship_factory,until_tick=to)
for way in ('for good','by the token'):
  for at in ('nothing fails','before anything','at its note','at the log line','at the end','acts sync','acts entry'):
    w=frigate_world(); h=_held(w,'second officer',every=30); w.run(29); h.model=Fake([WAYS[way]],loop=True); whole=World._second; f=[False]
    o,n={'nothing fails':(h,'door_act'),'before anything':(h,'door_act'),'at its note':(h,'note'),'at the log line':(w,'record'),'at the end':(h,'_save'),'acts sync':(A,'_sync'),'acts entry':(A,'_entry')}[at]
    real=getattr(o,n)
    def cannot(*a,**k):
        if f[0] and at!='nothing fails': raise RuntimeError(FAILS)
        return real(*a,**k)
    def breaks(self): whole(self); f[0]=True; raise Broken(SAID)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(World,'_second',breaks); m.setattr(o,n,cannot); tick_breaks(w)
    print('##',way,'|',at,'| told',FAILS in w.fault.trace,'| released',h.agent.released,h.agent.released_tick,[(l.tick,l.stamp) for l in h.agent.leavings],'now',w.clock.stamp(),'rule',seating(w,'captain',h.model_name).ok)
    d=json.loads(json.dumps(w.save()))
    for r in ROADS:
      for to in (None,29,28):
        try: g,rep=ld(d,r,to)
        except Exception as e: print('   ',r,to,type(e).__name__,str(e)[:150]); continue
        s=seating(g,'captain',h.model_name); a=[x for _,x in harnesses_of(g)]
        print('   ',r,to,'BARRED' if not s.ok else 'ask' if s.ask_again else 'free','| shown',[(x.agent.state,len(x.agent.leavings)) for x in a],'kept',len(g.leavings_kept or []),'| log same',g.log.digest()==w.log.digest(),'extra',len(list(g.log))-len(list(w.log)),[x[:90] for x in rep.words if 'parted' in x])
