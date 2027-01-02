"""V80: would the mend hold? `unseen_by` asked by `sees_her` in this process alone: the three orders at two miles, and the hail close aboard by night with her light shown. From a tree's root."""
import sys
sys.path[:0]=["."]
from freesail.world import lookout as L
import inspect
src=inspect.getsource(L.unseen_by).replace("d.lookout.has_of(d, vessel) not in UNSEEN","d.lookout.sees_her(d, vessel)"); assert "sees_her" in src
exec(src,L.__dict__)
for m in list(sys.modules.values()):
    if getattr(m,'unseen_by',None) is not None and m is not L: m.unseen_by=L.unseen_by
import freesail.orders.prize,freesail.orders.boat,freesail.orders.port,freesail.world.hail,freesail.world.dealings
for m in (freesail.orders.prize,freesail.orders.boat,freesail.orders.port,freesail.world.hail,freesail.world.dealings):
    if hasattr(m,'unseen_by'): m.unseen_by=L.unseen_by
sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
from freesail.world import signals as S
her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 51.7 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',colours='shown')
w=game('49 51.0 N 5 20.0 W',heading=90,speed=0,start='1805-06-12T22:40',ships=[her],orders=['heave to'],cap=1); w.run(60); v=w.vessels.find('Renard'); S.vessel_locker(v).lights='stern lantern'
for d in (0.2,0.35,2.0):
    for _ in range(2): v.position=destination(w.position,0.0,d*1852); w.run(60)
    v.position=destination(w.position,0.0,d*1852); print(d,[s.seen_as for s in w.lookout.sightings if s.feature.modern=='renard'],*[w.submit(o).text[:130] for o in ('hail the Renard','send the boat to the Renard','take possession of the Renard')],sep='\n   ')
