# what differs between the two roads, the values themselves, and the original play's own
import json,sys
sys.path.insert(0,'.')
from tests.test_load_to_a_moment import *
from tests.test_load_to_a_moment import _apart,_held,_speaks
import tests.test_load_to_a_moment as T
d=T.played.__wrapped__() if hasattr(T.played,'__wrapped__') else None
def at(x,path):
    return x
def walk(a,b,p=''):
    if type(a)!=type(b): yield p,a,b
    elif isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            yield from walk(a.get(k,'<none>'),b.get(k,'<none>'),f'{p}.{k}')
    elif isinstance(a,list):
        if len(a)!=len(b): yield p+'#',len(a),len(b)
        for i,(x,y) in enumerate(zip(a,b)): yield from walk(x,y,f'{p}[{i}]')
    elif a!=b: yield p,a,b
import collections
for to in (50,130,None):
    g={r:replay.replay(d,ship_factory,road=r,until_tick=to) for r in ROADS}
    s={r:json.loads(json.dumps(w.save())) for r,w in g.items()}
    a,b=(s[r] for r in ROADS)
    c=collections.OrderedDict()
    for p,x,y in walk(a,b):
        k=p.split('.')[-1]; c.setdefault((p.split('[')[0],k),[]).append((p,x,y))
    print('== to',to,'roads',ROADS)
    for k,v in c.items(): print('  ',k,len(v),[ (q,str(x)[:40],str(y)[:40]) for q,x,y in v[:3]])
    if to is None:
        for r in ROADS:
            cc=collections.Counter(p.split('[')[0]+'..'+p.split('.')[-1] for p,x,y in walk(d,s[r])); print('  play against',r,dict(cc))
    for r,w in g.items():
        for hu in w.hulls.values():
            for n,h in hu.agents.items(): print('   live',r,hu.ship.name,n,h._start_after_inputs,h._start_after_orders,str(h.agent.repeat_digest)[:12],h.agent.repeat_text,h.agent.repeat_count)
