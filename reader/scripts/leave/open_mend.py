# open.py <file...>: each by the checkpoint and by the replay, in this tree
import sys,os,json; sys.path.insert(0,os.getcwd())
import plant_mend
from freesail.core import replay as R
from freesail.api.session import ship_factory
def st(g):
    o=[]
    for q in g.hulls.values():
        for n,h in q.agents.items():
            if h.agent.released: continue
            a=h.agent
            try: l=a.leaves_said()
            except Exception as e: l=repr(e)
            o.append((q.ship.name,n,l))
    return o
for f in sys.argv[1:]:
    g,r=R.load_report(f,ship_factory); n=[x for q in g.hulls.values() for h in q.agents.values() for x in h.agent.notices if 'lapse' in x or 'Leave' in x]
    L=[x for x in r.words if 'eave' in x]
    print('##',os.path.basename(f),r.how,'\n   checkpoint',st(g),'\n   said to player:',L,'\n   station told the same:',[x for x in L if x in n]==L,len(n))
    d=json.load(open(f)); y=R.replay(d,ship_factory,road=R.BY_ACTS); print('   replay    ',st(y),'same logs' if [ (e.tick,e.text) for e in y.log]==[(e.tick,e.text) for e in g.log] else 'logs differ')
