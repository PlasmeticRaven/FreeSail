# twelve drawn of a cluster, the painter's wait ten seconds and shorter: how long, and what is told.  cluster.py
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from freesail.ui.painter import _about
kinds=["frigate","seventy-four","merchant brig","cutter"]; w=world(pos=(37.0,-0.5)); w.crewed_settings={"cap":12}
for i in range(12): put(w,kinds[i%4],"britain",at(w,90+25+2.2*i,900+230*i),"patrolling off Cartagena within 5 miles",name="S%d"%i)
w.run(61); c=Chromium()
for deck in (True,False):
    r=ask(w,"38" if deck else "218",**({"deck":True} if deck else {}))[1]
    for wait in (60.,10.,10.,10.,8.,6.):
        t=time.time(); g=c.draw(copy.deepcopy(r),wait)
        if isinstance(g,str): print(deck,wait,"LOST",g[:60],round(time.time()-t,1)); continue
        f=g["record"]["gl"]["in_frame"]; print(deck,"wait",wait,"took %.1f"%(time.time()-t),{k:f.get(k) for k in("of","shown","hidden","behind","against","far","untold")},"|",_about(f,deck,f["of"])[:110],flush=True)
c.close()
