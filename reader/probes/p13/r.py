# leavings not made again: each place, each road, each moment; what the table and doors say
import json,sys,pathlib,threading,itertools
sys.path.insert(0,'.')
import pytest
from tests.test_leaving_in_a_broken_second import *
from tests.test_leaving_in_a_broken_second import _broken_as_they_leave
from tests.test_clock_fault import ROADS
from freesail.agents.harness import harnesses_of, leavings_on
from freesail.agents.remote import Desk,DeskError
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
def desk(g): return Desk(threading.RLock(),lambda:g,saves_dir=tmp/'s',records_dir=tmp/'r',say=lambda x:None)
def ld(d,r,to):
    b={'name':'another','rules':'0000aaaa1111bbbb'} if r==replay.BY_ACTS else d['build']
    p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]})); return replay.load_report(p,ship_factory,until_tick=to)
def ask(g,m,ship=''):
    try: r=desk(g).station('officer of the watch',{'model_name':m,'door':'api','ship':ship}); return r['phase']
    except DeskError as e: return f'{e.status} {e.words[:170]}'
for who,way in itertools.product((OURS,HERS),('for good','by the token','a stand-down with a note')):
    mp=pytest.MonkeyPatch(); w,held=_broken_as_they_leave([who],way,mp,fails=who); mp.undo()
    ship='X' if who==HERS else ''
    d=json.loads(json.dumps(w.save())); f=w.fault; r0=seating(w,'captain',who)
    print('##',who,'|',way,'| kept',f.kept,'| now',w.clock.stamp(),'| left',[(l.how,l.tick,l.stamp) for l in held[who].agent.leavings],'| kept on game',[(k['station'],k['leaving']['tick'],k['leaving']['stamp']) for k in w.leavings_kept or []])
    print('   stopped game rule:',r0.ok,r0.ask_again,(r0.why or r0.asked_why)[:230])
    for r in ROADS:
        for to in (None,f.kept,f.kept-1,100):
            g,rep=ld(d,r,to); s=seating(g,'captain',who)
            row=[(x['station'],x['state'],x['line'][-70:]) for x in desk(g).stations() if x['model_name']==who]
            n=sum(1 for _,h in harnesses_of(g) for l in leavings_on(h) if l.identity==who)+len(g.leavings_kept or [])
            print('  ',r,to,'ok' if s.ok else 'BARRED','ask' if s.ask_again else '','records',n,row,[x[-110:] for x in rep.words if 'for good' in x or 'parted' in x])
            if to is None:
                print('      ask it:',ask(g,who,ship)); print('      ask another:',ask(g,'another',ship))
                k=len(list(g.log)); 
                try: g.run(70)
                except Exception as e: print('      run',type(e).__name__,e)
                print('      70 s on',[(h.model_name,h.agent.released) for _,h in harnesses_of(g) if h.model_name==who],[(e.tick,e.text[:110]) for e in list(g.log)[k:] if e.kind.startswith('agent')][:4])
                g2,_=ld(json.loads(json.dumps(g.save())),r,None); s2=seating(g2,'captain',who); print('      next save:', 'ok' if s2.ok else 'BARRED','ask' if s2.ask_again else '',len(g2.leavings_kept or []),g2.log.digest()==g.log.digest())
