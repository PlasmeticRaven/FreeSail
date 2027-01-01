"""data/scenarios/prize-home.yaml, untouched: the prize's crew as the game tells it, and who is in her. Plays and prints."""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import prizein as Z
from hands import *; import fight as F
w=F.begin("../../data/scenarios/prize-home"); A=list(crew(w.players).sailors); print("begin",Z.books(w)); 
for s in (121,60,600): w.run(s); print("tick",w.clock.tick,Z.books(w),"ours by birth",Z.own(w,A)); o(w,"the prize")
print("   told:",[e.text[:200] for e in w.players.log if "prize" in e.text.lower()][:4])
j=next((h for h in w.hulls.values() if h.ship.name.startswith("Deux")),None)
with w.as_hull(j): print("   her list:",w.submit("the people").text[-260:])
o(w,"close the Deux Freres"); w.run(900)
for t in ("send the boat to the Deux Freres for our hands","send the boat to the Deux Freres for her hands","send the boat to the Deux Freres with ten hands"): o(w,t)
w.run(3000); o(w,"the prize"); o(w,"send the boat to the Deux Freres for our hands"); w.run(4200); o(w,"the prize"); print(Z.books(w),"ours by birth",Z.own(w,A))
