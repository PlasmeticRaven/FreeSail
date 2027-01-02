"""V82: a voice out of the fog: all that is served of it, the snapshot, the readings and the log as sent, searched for who she is. From a tree's root."""
import sys,json,re; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p82/consort.py").read().split('if __name__')[0])
from freesail.api import queries; from freesail.ui.server import event_dict
w=world_at(49.5,-5.5,climatology=True,sky={"weather":"fog","visibility":"a cable"},crewed={"cap":0}); w.submit("heave to"); w.submit("keep the fog signals"); w.run(61); n=len(list(w.log))
q=destination(w.position,200.0,2*1852); order(w,f'ship: a brig-sloop "Racoon" of Britain at {q.lat_deg:.5f} N {-q.lon_deg:.5f} W, cruising off the Lizard, intent: cruise off the Lizard within 5 miles')
v=w.vessels.find("Racoon"); m=len(list(w.log))
for _ in range(3): v.position=destination(w.position,200.0,0.3*1852); w.run(61)
def flat(o,p=''):
    if isinstance(o,dict):
        for k,x in o.items(): yield from flat(x,f'{p}.{k}')
    elif isinstance(o,(list,tuple)):
        for i,x in enumerate(o): yield from flat(x,f'{p}[{i}]')
    else: yield p,o
r={}
for k in list(w.readings._registry._rows):
    try: r[k]=w.readings[k]
    except Exception: pass
ev=[event_dict(e) for e in list(w.log)[m:]]; print('voice:',[(e['text'],e['data']) for e in ev if e['kind'].startswith('hail')])
for name,o in (('snap',queries.snapshot(w)),('read',r),('sent',ev)):
    for p,x in flat(json.loads(json.dumps(o,default=str))):
        if isinstance(x,str) and re.search(r'racoon|brig|'+re.escape(v.id),x,re.I): print('  ',name,p,'|',x[:140])
