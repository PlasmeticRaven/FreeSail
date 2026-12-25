# an older save (written by the trunk) opened on the stage. write <dir> on the trunk; read <dir> on the stage
import os,sys; mode,ship,dir_=sys.argv[1],sys.argv[2],sys.argv[3]; sys.argv[1]='x'; sys.argv[2]=ship
exec(open(os.environ['S']+'/r/lib.py').read())
import json; from pathlib import Path
from freesail.core.events import Severity
def sails(w): return {k:str(getattr(v,'state',''))[-12:] for k,v in w.ship.sails.items() if 'jib' in k}
STAGES=('asleep','slept through an alarm','woken by an order','below','woke rested')
if mode=='write':
    for i,st in enumerate(STAGES):
        g=at_sea(ship,22); g.run(3*3600,show='xx')
        if st=='below': g.T('go below')
        else:
            g.T('sleep'); g.run(900,show='xx')
            if st=='slept through an alarm': g.w.record(Severity.URGENT,'lookout.breakers','Breakers right ahead!'); g.run(120,show='xx')
            if st=='woken by an order': g.T('set the jib'); g.run(120,show='xx')
            if st=='woke rested': g.run(4*3600,show='xx')
        g.W(st); print('   ',sails(g.w)); p=Path(dir_)/f'{ship}-{i}.json'; replay.save_to_file(g.w,p); print('   saved, marks:',json.loads(p.read_text()).get('wakes_below_from'))
else:
    for i,st in enumerate(STAGES):
        p=Path(dir_)/f'{ship}-{i}.json'; print('#####',st)
        for road in('checkpoint','transcript','acts'):
            if road=='checkpoint': x,rep=replay.load_report(p,ship_factory); how=rep.how+' | '+one(rep.words,200)
            else:
                try: x=replay.replay(json.loads(p.read_text()),ship_factory,road=replay.BY_TRANSCRIPT if road=='transcript' else replay.BY_ACTS); how=road
                except Exception as e: print('  ',road,'EXC',type(e).__name__,str(e)[:300]); continue
            g=G.__new__(G); g.w=x; g.d=Driver(x,compression=60.0); g.seen=[]; g.d.add_listener(g.hear); g.n=len(x.log); g.quiet=False
            print('  -- by',how,'| mark',x.wakes_below_from,'now',x.clock.tick); g.W('opened'); print('    ',sails(x),'last lines',[one(e.text,90) for e in list(x.log)[-2:]])
            x.run(120); g.told(); x.record(Severity.URGENT,'lookout.breakers','Breakers right ahead!'); x.run(60); g.told(); g.W('an urgent line after'); g.T('take in the jib','come on deck'); g.run(3600,show='xx'); g.T('sleep','set the jib'); g.W('slept again under the new rule')
