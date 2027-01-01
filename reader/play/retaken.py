import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import prizein as Z
from hands import *; from beside_of import beside
def men(w): return [x for x in w.submit("the people").text.split(". ") if "hands of" in x]
if sys.argv[1]=="refused":
    w,v,j=beside("a frigate","Juno"); w.world_order('ship "Juno": under the orders of the ship'); 
    o(w,"send the boat ashore"); w.run(60)
    for t in ("send the boat to the Juno with ten hands","send the boat to the Juno with twenty hands"): o(w,t); print("   ",Z.books(w),"| our list:",men(w),w.dealings.hands_of.keys())
    w.run(7000); o(w,"send the boat to the Juno with 250 hands"); o(w,"send the boat to the Juno with ten hands"); w.run(3000); print("   ",Z.books(w),men(w)); o(w,"send the boat to the Juno for our hands"); w.run(3000); print("   ",Z.books(w),men(w))
if sys.argv[1]=="retaken":
    w,v,j=beside("a merchant brig","Fly","France"); h=w.position; A=list(crew(w.players).sailors)
    dm=lambda x,a,b:f"{int(abs(x))} {(abs(x)-int(abs(x)))*60:.2f} {a if x>=0 else b}"
    print(w.world_order(f'ship: a frigate "Gloire" of France at {dm(h.lat_deg-0.003,"N","S")} {dm(h.lon_deg,"E","W")}, bound for Brest, intent: bound for Brest').text[:120]); print(w.world_order('ship "Gloire": order come to an anchor').text[:80]); w.run(300)
    def st(t):
        m=[p for p in w.registry.persons() if "Ward" in p.name]; print("  --",t,w.clock.tick,Z.books(w),"ours",Z.own(w,A),"| Ward:",[(p.home,p.hull,p.where,getattr(p,"confined_to",None)) for p in m]); o(w,"the prize"); o(w,"where is Mr Ward")
    o(w,'ship "Fly": a prize of the Amazon',True); w.run(120); st("ours"); 
    o(w,'ship "Fly": a prize of the Gloire',True); w.run(120); st("the Gloire's"); 
    with w.as_hull(j): print("     her list:",w.submit("the people").text[-420:],"|",w.submit("the prisoners").text[:200])
    o(w,"send for Mr Ward"); o(w,"send the boat to the Fly for our hands")
    o(w,'ship "Fly": a prize of the Amazon',True); w.run(120); st("ours again"); 
    with w.as_hull(j): print("     her list:",w.submit("the people").text[-420:],"|",w.submit("the prisoners").text[:200])
    o(w,"send the boat to the Fly for our hands"); w.run(4000); st("home")
