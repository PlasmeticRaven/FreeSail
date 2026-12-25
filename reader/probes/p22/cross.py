# saves with orders standing for want of hands, across the builds.  cross.py make|load DIR
import sys,json,pathlib; sys.path.insert(0,'.')
from freesail.api.session import make_world,ship_factory
from freesail.agents.fake import Fake,call,reply
from freesail.core import replay
from tests.test_knowledge import _officer_seated
D=pathlib.Path(sys.argv[2]); D.mkdir(exist_ok=True,parents=True); O=lambda *t: [call('submit_order',text=x) for x in t]; st=reply('',call('stand_by',until='eight bells'))
LT=lambda w:[(e.tick,e.kind,e.text) for e in w.log]
if sys.argv[1]=='make':
    which=sys.argv[3]; w=make_world(7,'data/ships/cutter.yaml'); w.run(300)
    A=('set the mainsail','set the topgallants'); B=('brace the yards square','brace the yards sharp up') if which=='waits' else ('sound the well',)
    if which=='behind': A=('set the mainsail','take in the mainsail'); B=('sound the well',)   # nothing wants hands: only a turn waited for
    if which=='told': A=('set the mainsail','take in the mainsail'); B=('set the mainsail',)
    _officer_seated(w,[st,reply('',*O(*A)),reply('',*O(*B)),st],loop=False); w.submit('you have the deck'); w.run(60); replay.save_to_file(w,D/'mid.json'); w.run(1500); replay.save_to_file(w,D/'end.json'); (D/'log.json').write_text(json.dumps(LT(w))); print('made',which,'lines',len(w.log),'new kinds',sum(e.kind=='evolution.manned' for e in w.log))
else:
    T=[tuple(x) for x in json.loads((D/'log.json').read_text())]
    for f in ('mid','end'):
        for how in ('checkpoint','replay'):
            if how=='replay': q=D/f'{f}_r.json'; q.write_text((D/f'{f}.json').read_text())
            else: q=D/f'{f}.json'
            try: w,rep=replay.load_report(q,ship_factory)
            except Exception as e: print('  ',f,how,type(e).__name__,str(e)[:300]); continue
            n=w.clock.tick; L=LT(w); P=[x for x in T if x[0]<=n]; w.run(1860-n if n<1860 else 60); M=LT(w)
            print('  ',f,how,rep.how,'| words the same at the load',L==P,'| only in it',[x for x in L if x not in P][:3],'| after',[x[:2]+(x[2][:60],) for x in M if x not in T and x[0]<=1860][:6],'|',[x[:230] for x in rep.words if 'parted' in x])
