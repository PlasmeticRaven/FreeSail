# where the acts differ between the two roads of one save
import sys,json,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
s=json.loads(pathlib.Path(sys.argv[1]).read_text()); g={r:json.loads(json.dumps(replay.replay(s,ship_factory,road=r).save()))['station_acts'] for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS)}; a,b=g.values(); o=s['station_acts']; print('save',len(o),'by transcript',len(a),'by acts',len(b))
def d(x,y): return [(i,p.get('tick'),p.get('station'),p.get('ship'),sorted(set(p)^set(q)),{k:(str(p.get(k))[:90],str(q.get(k))[:90]) for k in p if p.get(k)!=q.get(k)}) for i,(p,q) in enumerate(zip(x,y)) if p!=q][:4]
print('transcript v save',d(a,o)); print('acts v save',d(b,o))
