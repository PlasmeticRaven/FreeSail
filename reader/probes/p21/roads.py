# the mark and the line by the three roads, every line of the log; and across builds.  roads.py make|load DIR
import sys,json,pathlib,collections; sys.path.insert(0,'.')
from freesail.api.session import make_world,ship_factory
from freesail.agents.fake import Fake,call,reply
from freesail.core import replay
from tests.test_knowledge import _officer_seated
D=pathlib.Path(sys.argv[2]); D.mkdir(exist_ok=True,parents=True); O=lambda t: call('submit_order',text=t); stand=reply('',call('stand_by',until='eight bells'))
L=lambda w:[(e.tick,e.kind,e.text) for e in w.log]; END=2400
def show(w): return [(e.tick,e.kind) for e in w.log if e.tick>300 and e.kind in ('evolution.manned','agent.resumed')]
def few(w): return [(i.evo.id,i.subject_id) for i in w.ship.extra['evolutions'].instances if i.params.get('told_few')]
if sys.argv[1]=='make':
    w=make_world(7,'data/ships/cutter.yaml'); w.run(300)
    s1=reply('',O('sound the well'),O('set the mainsail')); s2=reply('',O('set the topgallants'),O('brace the yards square')); s3=reply('',O('take in the jib'),O('set the foresail'))
    _officer_seated(w,[stand,s1,s2,stand,s3,stand],loop=False); w.submit('you have the deck'); w.run(60); replay.save_to_file(w,D/'mid.json'); print('marked at the save',few(w)); w.run(END-w.clock.tick); replay.save_to_file(w,D/'end.json'); (D/'log.json').write_text(json.dumps(L(w))); print('played: lines and wakes',show(w))
else:
    T=[tuple(x) for x in json.loads((D/'log.json').read_text())]
    for f in ('mid','end'):
        d=json.loads((D/f'{f}.json').read_text())
        for how in ('checkpoint','transcript','acts'):
            if how=='checkpoint': w,rep=replay.load_report(D/f'{f}.json',ship_factory)
            else:
                b=d['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q=D/f'q_{how}.json'; q.write_text(json.dumps(d|{'build':b,'builds':[b]})); w,rep=replay.load_report(q,ship_factory)
            m=few(w); n=w.clock.tick; same0=L(w)==[x for x in T if x[0]<=n]; w.run(END-n); A=L(w); print(f,how,rep.how,getattr(rep,'road',''),'| marks',m,'| log at the load same',same0,'| run on',show(w),[x[:200] for x in rep.words if 'parted' in x])
