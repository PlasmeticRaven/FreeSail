# one fault in the writing of a leaving: inside a second, and between two (a live door); once, and every time
import json,sys,pathlib,threading
sys.path.insert(0,'.')
import pytest
from tests.test_leaving_in_a_broken_second import *
from tests.test_leaving_in_a_broken_second import _held
from freesail.agents.harness import harnesses_of
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
def ld(d,r,to):
    b={'name':'another','rules':'0000aaaa1111bbbb'} if r==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]})); return replay.load_report(p,ship_factory,until_tick=to)
class Slow(Fake):
    def reply(s,t): return None
for where in ('inside a second','between two'):
  for way in ('for good','by the token','a stand-down with a note'):
    for at in ('its journal','the log'):
      for often in ('once','always'):
        w=frigate_world(); h=_held(w,'second officer',every=30); w.submit(w.stations.holder('second officer').name+', you have the deck'); w.run(29)
        h.model=Slow([Reply()],loop=True) if where=='between two' else Fake([WAYS[way]],loop=True)
        o,n=(h,'note') if at=='its journal' else (w,'record'); real=getattr(o,n); f=[0]
        def bad(*a,**k):
            kind=str(k.get('kind') or (a[1] if len(a)>1 else ''))
            if kind in ('agent.opted_out','agent.stopped','agent.handover') and (often=='always' or not f[0]): f[0]+=1; raise Broken(SAID)
            return real(*a,**k)
        said=''
        with pytest.MonkeyPatch.context() as m:
            m.setattr(o,n,bad)
            if where=='between two':
                w.run(1); 
                try: h.deliver(WAYS[way])
                except Exception as e: said=f'raised to the door: {type(e).__name__}'
            else:
                try: w.run(1)
                except Exception as e: said=f'raised by the clock: {type(e).__name__}'
        a=h.agent
        print('##',where,'|',way,'|',at,often,'| faults',f[0],said,'| tick',w.clock.tick,'stopped' if w.fault else 'going','| released',a.released,repr(a.released_reason)[:60],'leavings',[(l.how,l.tick,l.final) for l in a.leavings],'deck',a.deck,'rule',seating(w,'captain',h.model_name).ok)
        print('   log says',[e.text[:110] for e in w.log.all() if e.kind in ('agent.opted_out','agent.stopped')],'| journal',[e.text[:60] for e in h.journal.entries if e.kind in ('agent.opted_out','agent.stopped','agent.handover')],'| table',[s['line'][-60:] for s in Desk(threading.RLock(),lambda:w,saves_dir=tmp/'s',records_dir=tmp/'r',say=lambda x:None).stations()])
        if not w.fault:
            try: w.run(40)
            except Exception as e: print('   going on',type(e).__name__,e)
        d=json.loads(json.dumps(w.save()))
        for r in ROADS:
            try: g,rep=ld(d,r,None)
            except Exception as e: print('  ',r,'NOT LOADED',type(e).__name__,str(e)[:200]); continue
            print('  ',r,[(x.agent.released,len(x.agent.leavings)) for _,x in harnesses_of(g)],'rule',seating(g,'captain',h.model_name).ok,'log same',g.log.digest()==w.log.digest(),[x[:120] for x in rep.words if 'parted' in x or 'still in' in x])
