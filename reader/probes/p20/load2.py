# each save loaded by checkpoint and by both roads, to its end and to moments between: where the player is, held to the play.  load.py DIR SCENE...
import json,sys,pathlib,pickle
sys.path.insert(0,'.'); sys.path.insert(0,'/tmp/probes/p20'); import plan
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
D=pathlib.Path(sys.argv[1]); bad=0
def where(w): return (str(getattr(players_person(w),'hull','')),str(w.followed))
for name in sys.argv[2:]:
    t=pickle.load(open(D/f'{name}.pkl','rb')); d=json.loads((D/f'{name}.json').read_text()); m=t['marks']; end=t['end']
    moms=sorted({x for v in m.values() for x in (v-200,v-1,v,v+1,v+30)}|({end-5} if m else {end//2})); moms=[x for x in moms if 0<x<end]
    def one(how,w,rep,to):
        global bad
        T=w.clock.tick; ok=where(w)==t['at'].get(T,where(w)); logs=all([(e.tick,e.kind,e.text) for e in h.log.all()]==[x for x in t['log'].get(str(k),[]) if x[0]<=T] or None for k,h in w.hulls.items()) if to is not None else all(h.log.digest()==t['digest'].get(str(k)) for k,h in w.hulls.items())
        w.run(3); after=where(w)
        extra=[x[:300] for x in rep.words if 'You ' in x or 'you ' in x or 'parted' in x]; bad+=not ok; print(name,how,'to',to,'OK' if ok else '!! has %s, play %s'%(where(w),t['at'].get(T)),'logs same',logs,'3 s on',after,extra if to is None or extra else '',flush=True)
    w,rep=replay.load_report(D/f'{name}.json',ship_factory); print(name,rep.how); one('checkpoint',w,rep,None)
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        b=d['build'] if r==replay.BY_TRANSCRIPT else {'name':'another','rules':'0000aaaa1111bbbb'}
        q=D/'l'/f'{name}_{r}.json'; q.parent.mkdir(exist_ok=True); q.write_text(json.dumps(d|{'build':b,'builds':[b]}))
        for to in [None]+(moms if r==replay.BY_TRANSCRIPT else moms[::3]):
            try: w,rep=replay.load_report(q,ship_factory,until_tick=to)
            except replay.ReplayRefused as e: print(name,r,to,'REFUSED',e.report.words); continue
            one(rep.road,w,rep,to)
print('wrong',bad)
