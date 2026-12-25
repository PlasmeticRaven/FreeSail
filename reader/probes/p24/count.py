# does the count that places acts and replies move?  a game with an officer who writes and orders every minute; the save governs at a load; an officer goes on after it; saves over saves, by checkpoint and both roads, held to the line, the inputs and the acts.  count.py DIR SCENE [make]
import json,sys,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents import Harness,SamplingPolicy,Reply
from freesail.agents.agent import officer
from freesail.agents.fake import Fake,call
from freesail.world.knowledge import players_person
from tests.test_between_hulls import _brig_alongside
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True); scene=sys.argv[2]
def where(w): return (str(getattr(players_person(w),'hull','')),str(w.followed))
def writer(tag):
    n=[0]
    def act(last,turns):
        if 'tool_results' in last: return Reply()
        n[0]+=1; return Reply(calls=(call('journal',note=f'{tag} {n[0]}'),call('submit_order',text=f'say {tag} {n[0]}')))
    return Fake([act],loop=True)
w,b,x=_brig_alongside(); him=w.people.captain
def seat(hu,tag):
    h=Harness(hu,officer(SamplingPolicy.in_lockstep(60,'urgent'),world=hu),writer(tag)); h.model_name,h.door,h.save_fn='officer '+tag,'runner',lambda *_:None; h.start(); return h
seat(w,'ours'); seat(x,'hers')
def there(h):
    while where(w)!=(h,h): w.run(1); assert w.clock.tick<6000
if scene=='home': w.submit(f'send the boat to the X with {him.name}'); there(str(x.id)); w.run(60); w.submit('say aboard her'); w.submit('come aboard'); there('the ship'); w.run(60); w.submit('set the royals'); w.run(60); w.submit('say all is well'); w.run(61)
if scene=='away': w.submit(f'send the boat to the X with {him.name}'); there(str(x.id)); w.run(60); w.submit('say aboard her'); w.run(200)
d=json.loads(json.dumps(w.save()))
for e in d['inputs']:
    if scene=='home' and e.get('order')=='come aboard': e['order']='say I stay'
    if scene=='away' and str(e.get('order')).startswith('send the boat'): e['order']='say I stay at home'
L=lambda g:{k:[(e.tick,e.kind,e.text) for e in h.log.all()] for k,h in g.hulls.items()}
J=lambda g:{k:{n:[(e.tick,e.kind,e.text) for e in j.entries] for n,j in h.agent_journals.items()} for k,h in g.hulls.items()}
def key(s): return ([{k:v for k,v in e.items()} for e in s['inputs']],[(a.get('tick'),a.get('station'),a.get('ship'),a.get('after_inputs'),[k for k in a if k not in('tick','station','ship','after_inputs')]) for a in s['station_acts']],s['his_moves'])
def load(s,how,name):
    if how=='checkpoint': return replay.load_report(D/f'{name}.json',ship_factory)
    b=s['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q=D/'q.json'; q.write_text(json.dumps(s|{'build':b,'builds':[b]})); return replay.load_report(q,ship_factory)
print('##',scene,'played: at',w.clock.tick,where(w),'inputs',len(d['inputs']),'acts',len(d['station_acts']))
for first in ('transcript','acts'):
    g,rep=load(d,first,''); print(first,'the save governs:',where(g),'inputs',len(g.inputs),'the save had',len(d['inputs']),[m for m in g.his_moves][-2:],[l[:120] for l in rep.words if 'you were with' in l])
    for gen in range(3):
        for hid,hu in g.hulls.items():
            for h in hu.agents.values():
                if not h.agent.released: h.take_over(writer(f'gen{gen} {"ours" if hid=="the ship" else "hers"}'))
        g.submit('say I am here'); g.run(90); g.submit('set the topgallants'); g.run(65); s=json.loads(json.dumps(g.save())); replay.save_to_file(g,D/'g.json'); K=key(s); A,B=L(g),J(g)
        for how in ('checkpoint','transcript','acts'):
            r,rp=load(s,how,'g'); k=key(json.loads(json.dumps(r.save()))); print('  gen',gen,how,'player',where(r)==where(g),'logs',L(r)==A,'journals',J(r)==B,'inputs',k[0]==K[0],'acts',k[1]==K[1],'moves',k[2]==K[2],[x[:160] for x in rp.words if 'parted' in x or 'you were with' in x])
        g=r
    if first=='transcript': replay.save_to_file(g,D/f'{scene}_tip.json'); (D/f'{scene}_tip.log').write_text(json.dumps(L(g)))
