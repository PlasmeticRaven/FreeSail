"""Saves in the middle of a signal and its answer. saves.py K make|open DIR : `make` saves and plays on, writing each save's own end; `open` opens every save there by three roads and plays on."""
import sys,json,pathlib; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); O=pathlib.Path(sys.argv[3]); O.mkdir(parents=True,exist_ok=True)
def both(w): v=w.vessels.find('Medusa'); return [[(e.tick,e.kind,e.text) for e in w.log],[(e.tick,e.kind,e.text) for e in crewlog(v)]]
if sys.argv[2]=='make':
    for start,d in (('1805-06-12T23:00','night'),('1805-06-12T11:00','day')):
        w=world([consort(1.8)],start=start); w.run(180); w.submit('make the signal to heave to')
        for name,k in (('bending-on',30),('up-not-read',60),('read-not-answered',100),('answer-bending-on',90),('answer-up',150)):
            w.run(k); f=O/f'{d}-{name}.json'; replay.save_and_say(w,f); c=replay.trial_copy(w,raising=True); n=len(both(w)[0]); c.run(900); json.dump([both(w),both(c)],open(O/f'{d}-{name}.end','w'))
else:
    for f in sorted(O.glob('*.json')):
        here,end=json.load(open(f.with_suffix('.end'))); J=lambda x: json.loads(json.dumps(x))
        for road in ('checkpoint','transcript','acts'):
            try:
                if road=='checkpoint': c,r=replay.load_report(f,ship_factory); how=r.how
                else: c=replay.replay(json.loads(f.read_text()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
                a=J(both(c)); c.run(900); b=J(both(c)); dif=[x for x,y in zip(b[0]+b[1],end[0]+end[1]) if x!=y][:2]
                print(f.stem,how,'| same at the save',a==here,'| same after',b==end,dif if b!=end else '',flush=True)
            except Exception as e: print(f.stem,road,'FAILED',repr(e)[:200])
