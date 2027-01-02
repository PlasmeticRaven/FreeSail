"""V82: the mend tried in this process alone: the boat's pull asks for her or her light (`has_of`), and the other orders go on asking for her alone. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p82/consort.py").read().split('if __name__')[0])
from freesail.world import lookout as L
real=L.unseen_by
def pull(world_,body,words):
    import inspect
    who=inspect.stack()[1].filename
    if who.endswith('orders/boat.py') and any(d.lookout.has_of(d,body) not in L.UNSEEN for d in (getattr(world_,'own',world_),world_) if getattr(d,'lookout',None) is not None): return ""
    return real(world_,body,words)
L.unseen_by=pull
for nm in (1.3,2.0):
    w,v,at=world(nm,boat=True); print(nm,w.submit("pull for the Active").text[:110])
    w,v,at=world(nm); print('  deck',w.submit("hail the Active").text[-60:],w.submit("send the boat to the Active with the boatswain").text[-50:])
