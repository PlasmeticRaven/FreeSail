"""V63: a sea that stands about a boat's limit in a gusty wind: how often she is told and told again. WIND GUST from a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); from caught import *
wind,gust=float(sys.argv[1]),float(sys.argv[2])
w=make("cutter",wind,gust); w.run(5); own=w.own; out=[]; say(w,"go to the boat"); b=w.own
for k in range(24*60):
    w.run(60); 
    if w.own is not b: break
L=sea(b.log); print("after",round(w.clock.tick/3600,1),"h: lines to the boat",len(L),"lost" if own.dealings.boat.lost else "alive","sea",round(sea_of(w).height_m,2)); [print("   ",t,x[-110:]) for t,_,x in L[:12]]
