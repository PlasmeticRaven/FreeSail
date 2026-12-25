# the launch manned, followed by a driver's word, and the player goes into her then: is the move written, and do both roads give the same game?
import json,sys,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
from tests.test_between_hulls import _brig_alongside
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True)
w,b,x=_brig_alongside(); where=lambda g:(str(getattr(players_person(g) or 0,'hull','')),g.followed)
def say(o):
    e=w.submit(o); print(w.clock.tick,o,'->',e.text[:150],where(w),list(w.hulls),flush=True)
say('man the launch'); w.run(30)
boat=[h for h in w.hulls.values() if h.id not in ('the ship','ship-1')]
if boat: w.follow(boat[0].id); w.run(10); print('follows',w.followed,where(w))
say('go to the boat'); w.run(60); print(where(w),w.his_moves); say('go aboard'); w.run(120); print(where(w),w.his_moves)
d=json.loads(json.dumps(w.save())); L=lambda g:{k:[(e.tick,e.text) for e in h.log.all()] for k,h in g.hulls.items()}
for how in ('transcript','acts'):
  for to in (None,80):
    bd=d['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q=D/'q.json'; q.write_text(json.dumps(d|{'build':bd,'builds':[bd]})); g,rep=replay.load_report(q,ship_factory,until_tick=to)
    A,B=L(w),L(g); print(how,to,where(g),g.his_moves,all(B[k]==[e for e in A.get(k,B[k]) if e[0]<=g.clock.tick] for k in B),[l[:300] for l in rep.words if 'parted' in l or 'ou were' in l],flush=True)
