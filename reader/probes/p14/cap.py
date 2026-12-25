# the game's captain bound for St Malo at an hour and wind, watched on
import sys,time; sys.path[:0]=[".","tests"]
from tests.test_ports import _off_st_malo
from freesail.world.geo import bearing_and_distance as bd
hr,wind,hours=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); intent=sys.argv[4] if len(sys.argv)>4 else "bound for St Malo"
w=_off_st_malo(hr,wind,intent=intent); P=w.ports.ports["st-malo"]; n=0; t=time.time()
for i in range(int(hours*4)):
    w.run(900); ev=list(w.log)[n:]; n=len(list(w.log))
    for e in ev:
        if e.kind.startswith(("captain.","port.","ship.","order.rej","ground")) and e.kind not in("captain.state_",): print(e.stamp if hasattr(e,"stamp") else e.tick,e.kind,e.text[:170],flush=True)
    if i%16==0: print("  ..%.1fh road %.2f bay %.2f nm"%(w.clock.tick/3600,bd(w.position,P.anchorage.position)[1]/1852,bd(w.position,P.outer_road.position)[1]/1852),"%.0f s"%(time.time()-t),flush=True)
c=w.captain if hasattr(w,"captain") else None; print("END",getattr(c,"state",None),getattr(getattr(c,"intent",None),"done",None))
