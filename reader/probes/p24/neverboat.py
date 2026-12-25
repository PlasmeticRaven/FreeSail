# the launch the player ordered from is never in the replay (the order that hoists her out changed in the save): are the orders given from her carried out where the player is, and what does the loader say of them?
import json,sys,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.knowledge import players_person
from tests.test_between_hulls import _brig_alongside
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True)
w,b,x=_brig_alongside(); where=lambda g:(str(getattr(players_person(g) or 0,'hull','')),g.followed)
w.run(30); print(w.submit('go to the boat').text[:60]); w.run(30); print(w.submit('say one from the boat').text[:60]); w.run(20); print(w.submit('say two from the boat').text[:60]); w.run(60)
d=json.loads(json.dumps(w.save())); print('play',where(w),w.his_moves)
for e in d['inputs']:
    if e.get('order')=='go to the boat': e['order']='say here'
for how in ('transcript','acts'):
    bd=d['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q=D/'q.json'; q.write_text(json.dumps(d|{'build':bd,'builds':[bd]}))
    try: g,rep=replay.load_report(q,ship_factory)
    except Exception as e: print(how,type(e).__name__,str(e)[:500]); continue
    print(how,where(g),g.his_moves,[(e.tick,e.text[:70]) for e in g.log.all() if 'from the boat' in e.text],*[l[:600] for l in rep.words],sep='\n    ',flush=True)
