# the cruiser's pin: his history on a tree, as built ("new") or with the floor of a knot put back in memory ("floor")
import sys,os
tree,mode=sys.argv[1:3]; os.chdir(tree); sys.path.insert(0,tree)
import tests.test_brains as TB
from freesail.world import crews,ships as S
crews.CREWED_CAP=0
if mode=="floor":
    o=S.Vessel.pace_kn
    def f(self,course,wf,wk):
        kn=o(self,course,wf,wk); off=abs((course-wf+180)%360-180)
        return max(1.0,kn) if self.pace_override_kn is None and off>=self.polar.closest_deg else kn
    S.Vessel.pace_kn=f
w=TB.world_at(49.5,-5.5); w.submit("set plain sail"); w.submit("heave to")
s=TB.put(w,"schooner","britain","49 45 N 5 35 W","bound for Falmouth","bound for Falmouth",name="Betsey")
b=TB.put(w,"brig-sloop","france","49 43 N 5 39 W","bound for Brest","bound for Brest",name="Renard"); s.sailing_factor=0.1
w.run(600); k=s.speed_kn; w.run(2100); print(mode,"schooner %.2f kn"%k,b.brain.history,s.nation)
