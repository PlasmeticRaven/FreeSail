# a model seated through the desk by each door leaves by each way, the note or the log's line failing: what the door hears, the log, the save made at it, and that save loaded
import json,sys,pathlib,threading,shutil
sys.path.insert(0,'.')
import pytest
from freesail.agents.remote import Desk,DeskError,DOORS
from freesail.agents import OPT_OUT_TOKEN,consent
from freesail.agents.harness import harnesses_of,seating
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_clock_fault import frigate_world
D=pathlib.Path(sys.argv[1]); shutil.rmtree(D,ignore_errors=True); M='a stand-in'
def C(n,**a): return {'calls':[{'name':n,'args':a}]}
WAYS={'opt_out for good':C('opt_out',reason='Enough.',final=True),'opt_out':C('opt_out',reason='Enough.'),'the token':{'text':OPT_OUT_TOKEN},'stand_down':C('stand_down'),'the door closes':None,'opt_out after a release':C('opt_out',reason='Enough.',final=True)}
n=bad=0
for door in DOORS:
  for turn in ('its turn open','out of turn'):
    for way,body in WAYS.items():
      for at in ('note','record'):
        w=frigate_world(); said=[]; sv=D/f's{n}'; sv.mkdir(parents=True); rec=D/f'r{n}'; consent.Record(M,'a test runtime','2026-09-26',consent.YES,answer='Yes.',drill=consent.DRILL_PASSED).write(rec); k=Desk(threading.RLock(),lambda:w,saves_dir=sv,records_dir=rec,say=said.append)
        r=k.station('second officer',{'model_name':M,'door':door}); key=r.get('key')
        h=w.agents.get('second officer')
        if h is None: print(door,'NOT SEATED',str(r)[:300]); raise SystemExit
        if turn=='out of turn':
            if h.open_sample is not None: k.reply('second officer',{'key':key,**C('stand_by',until='an hour')})
        w.run(20)
        if way.endswith('release'): h.door_act('stand_down','the driver stopped','the door')
        for f in sv.iterdir(): f.unlink()
        o=h if at=='note' else w; real=getattr(o,at); L=len(w.log.all()); hits=[0]
        def bad_(*a,**kw):
            kind=str(kw.get('kind') or (a[1] if len(a)>1 else ''))
            if kind in ('agent.opted_out','agent.stopped'): hits[0]+=1; raise OSError('no room')
            return real(*a,**kw)
        err=''
        with pytest.MonkeyPatch.context() as m:
            m.setattr(o,at,bad_)
            try: r=k.release('second officer','the client went away',key) if body is None else k.reply('second officer',{'key':key,**body})
            except Exception as e: err=type(e).__name__
        fs=sorted(x for x in sv.glob('*.json')); out=[]
        for f in fs:
            for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
                g=replay.replay(json.loads(f.read_text()),ship_factory,road=road); a=g.agents['second officer'].agent; out.append((a.released,seating(g,'captain',M).ok))
        final='good' in way or 'release' in way; ok=h.agent.released and len(fs)==1 and all(x==(True,not final) for x in out); bad+=not ok; n+=1
        lines=[e.text[:60] for e in w.log.all()[L:] if e.kind in ('agent.opted_out','agent.stopped')]
        print('OK ' if ok else '!! ',door,'|',turn,'|',way,'|',at,'hit',hits[0],'| door hears',err or str(r.get('words'))[:70],'| saves',len(fs),out,'| log',len(lines),'| said',[x[:70] for x in said[-1:]] if not ok else '',flush=True)
print('cases',n,'wrong',bad)
