# one captain's sail in, watched: python watch.py SHIP HOUR WIND HOURS LOW(hours after)
from base import *
sh,hr,wind,hrs=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
w=world(pos=(50.27,-3.45),head=310.,speed=3.,intent="bound for Dartmouth",ports=["dartmouth","torbay","plymouth","falmouth","brest"],hour=hr,wind=wind,ship=sh,chart="atlantic-east"); A=w.ports.ports["dartmouth"].anchorage.position; n=0; dr=float(w.ship.hull.spec.draught_m); low=99; g=0
for i in range(int(hrs*30)):
    w.run(120); ev=list(w.log)[n:]; n+=len(ev); d=w.chart.depth_at(w.position); u=d+w.tide_height_m-dr; low=min(low,u)
    for e in ev:
        if e.kind=="ship.aground": g+=1
        if e.kind.startswith(("captain.","port.pilot","ship.anch","ship.brou","ship.agr")) or (e.kind.startswith("order") and w.clock.tick<12000 and bd(w.position,A)[1]<4200 and any(x in e.text for x in("nchor","ower","shorten","topsail","courses","steer","conn"))): print(e.tick,"%.4f %.4f"%(w.position.lat_deg,w.position.lon_deg),e.kind,e.text[:200])
print("END",TREE,sh,hr,wind,"at %.4f %.4f"%(w.position.lat_deg,w.position.lon_deg),"%.0f m off"%bd(w.position,A)[1],"least under keel %.1f"%low,"groundings",g)
