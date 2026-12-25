import sys, os, json; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
w=T._track_world(); bad=[]; ok=[]
c=w.hulls and next(iter(w.hulls.values()))
from freesail.world import captains as K
class S:  # the captain's own words for a spot
    world=w
for pid,port in sorted(w.dealings.ports.items()):
    words=K.Captain._spot_words(S,port.anchorage) if hasattr(K,"Captain") else port.anchorage.name
    e=w.submit(f'standing order "a{len(ok)+len(bad)}": at a sounding, if the distance to {words} is under 1.8 miles and the depth of water is under 9 fathoms and the speed is over 2 knots then come to an anchor')
    (bad if e.kind=="order.rejected" else ok).append((pid,words,e.text[:200]))
print("read",len(ok),"refused",len(bad))
for b in bad: print(b)
json.dump([o[0] for o in ok],open(os.environ["OUT"],"w"))
