# scenarios of one's choosing: played, another ship followed by a driver's word and the player's again, saved each time, loaded by both roads, and the next save loaded: what the loader says of "you" or a parting.  some.py DIR NAME...
import json,sys,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True); q=D/'q.json'
def load(d,how):
    bd=d['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q.write_text(json.dumps(d|({'build':bd,'builds':[bd]} if how!='as it is' else {}))); return replay.load_report(q,ship_factory)
L=lambda g:[(e.tick,e.kind,e.text) for e in g.log.all()]
def look(tag,w):
    d=json.loads(json.dumps(w.save())); print('  ##',tag,'followed',w.followed,'body',w.his_body,'moves',d.get('his_moves'),'player_in',d.get('player_in'),flush=True)
    for how in ('transcript','acts'):
        g,r=load(d,how); g2,r2=load(json.loads(json.dumps(g.save())),'as it is')
        for t,x,rr in (('load',g,r),('next',g2,r2)): print('    ',how,t,'followed',x.followed,x.his_moves,'log same',L(x)==L(w),[l[:300] for l in rr.words if 'parted' in l or 'ou were' in l or 'aboard' in l],flush=True)
for n in sys.argv[2:]:
    print('==',n,flush=True); sf=load_scenario(f'data/scenarios/{n}.yaml'); w=make_scenario_world(sf); begin(w,sf); [w.run(5) for _ in range(26) if len(w.hulls)<2]; first=w.followed
    others=[h for h in w.hulls if h!=first]; print('  first',first,'own',w.__dict__['_own'].id,'others',others[:4])
    if others: w.follow(others[0]); w.run(5); look('another followed',w); w.follow(first or 'nobody')
    w.run(5); look('and back',w)
