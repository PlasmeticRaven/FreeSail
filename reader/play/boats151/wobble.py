"""The door's reader's own count (VERDICT-57): the parting's line in an hour about a mile, and about other distances. Calls the function with the distance written. wobble.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
from freesail import units; import freesail.world.geo as G
w,j=scene(); say(w,'send the boat to the Juno with Mr Pearce'); home(w)
for lo,hi in ((.99,1.01),(.9,1.1),(.7,1.3),(.51,1.2),(.45,1.2)):
    w.people.__dict__.pop('_parted_told',None); n=0; real=G.bearing_and_distance
    for i in range(60):
        d=hi if (i//(1 if lo>.9 else 5))%2 else lo; G.bearing_and_distance=lambda a,b,_d=d:(real(a,b)[0],_d*units.NAUTICAL_MILE)
        try: n+=len(w.people._parted_from_her_own())
        finally: G.bearing_and_distance=real
    print(lo,hi,'lines in an hour',n)
