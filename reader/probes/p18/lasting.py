# ONE cause that lasts, at each place of a leaving: from the second the model leaves in, the place fails each time
import json,sys,pathlib
sys.path.insert(0,'.')
import pytest
from tests.test_leaving_in_a_broken_second import *
from tests.test_leaving_in_a_broken_second import _held
from freesail.core import acts as A
from freesail.agents.harness import harnesses_of
import freesail.agents.harness as HM
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
def ld(d,r,to):
    b={'name':'another','rules':'0000aaaa1111bbbb'} if r==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]})); return replay.load_report(p,ship_factory,until_tick=to)
class Slow(Fake):
    def reply(s,t): return None
for where in ('inside a second','between two'):
 for way in ('for good','by the token'):
  for at in ('leave itself','acts entry','acts sync','_release','_has_left','_sync_captain','_save'):
    w=frigate_world(); h=_held(w,'second officer',every=30); w.run(29)
    h.model=Slow([Reply()],loop=True) if where=='between two' else Fake([WAYS[way]],loop=True)
    o,n={'leave itself':(h,'leave'),'acts entry':(A,'_entry'),'acts sync':(A,'_sync')}.get(at,(h,at)); real=getattr(o,n); armed=[False]; f=[0]
    def bad(*a,**k):
        if armed[0]: f[0]+=1; raise RuntimeError(FAILS)
        return real(*a,**k)
    L=Harness._take_reply
    def take(self,r): armed[0]=True; return L(self,r)
    said='nothing raised'
    with pytest.MonkeyPatch.context() as m:
        m.setattr(o,n,bad); m.setattr(Harness,'_take_reply',take)
        try:
            w.run(1)
            if where=='between two': h.deliver(WAYS[way])
        except Exception as e: said='raised '+type(e).__name__
    a=h.agent; d=json.loads(json.dumps(w.save())); out=[]
    for r in ROADS:
        try: g,rep=ld(d,r,None); out.append((r,[(x.agent.state) for _,x in harnesses_of(g)],'ok' if seating(g,'captain',h.model_name).ok else 'BARRED','kept',len(g.leavings_kept or [])))
        except Exception as e: out.append((r,'NOT LOADED',type(e).__name__,str(e)[:160]))
    print(where,'|',way,'|',at,'| faults',f[0],said,'|','stopped' if w.fault else 'going','| in the game',a.state,[(l.how,l.final) for l in a.leavings],'BARRED' if not seating(w,'captain',h.model_name).ok else 'ok','told' if w.fault and 'could not be made again' in w.fault.trace else '','|',out,flush=True)
