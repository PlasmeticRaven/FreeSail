import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import prizein as Z
from hands import *; from beside_of import beside
from freesail.world import prizes as P
def men(w): return [x for x in w.submit("the people").text.split(". ") if "hands of" in x]
w,v,j=beside("a frigate","Juno"); w.world_order('ship "Juno": under the orders of the ship'); o(w,"send the boat to the Juno with 250 hands"); print("   unmarked",Z.books(w),men(w))
o(w,"send the boat ashore"); w.run(60)
for _ in range(4): o(w,"send the boat to the Juno with fifty hands")
print("   ",Z.books(w),men(w)); w.run(7000); o(w,"send the boat to the Juno with 250 hands"); o(w,"send the boat to the Juno with her hands")
print("== retaken by the French"); w,v,j=beside("a merchant brig","Fly","France"); A=list(crew(w.players).sailors); o(w,'ship "Fly": a prize of the Amazon',True); w.run(600); t=w.clock.tick
P.retake(w,j.vessel,by="her own people rising",how="retaken"); w.run(120)
m=[p for p in w.registry.persons() if "Ward" in p.name]; print("  ",Z.books(w),"ours",Z.own(w,A),"Ward",[(p.home,p.hull,p.where,getattr(p,"confined_to",None)) for p in m]); o(w,"the prize"); o(w,"send the boat to the Fly for our hands"); print("   told:",[e.text[:200] for e in w.players.log if e.tick>=t and "Fly" in e.text][:4])
with w.as_hull(j): print("   her list:",w.submit("the people").text[-250:],"|",w.submit("the prisoners").text[:250])
