# the game's captain of the player's ship: python cap.py SHIP HOUR WIND HOURS in|out
from base import *
from freesail.world import regimes
sh,hr,wind,hrs,way=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
D0=(50.3503,-3.5744) if TREE=="new" else (50.3490,-3.5712)
common=dict(ports=["dartmouth","torbay","plymouth","falmouth","brest"],hour=hr,wind=wind,ship=sh,chart="atlantic-east")
if way=="in": w=world(pos=(50.27,-3.45),head=310.,speed=3.,intent="bound for Dartmouth",**common)
else:
    w=world(pos=D0,head=200.,speed=0.,intent="bound for Falmouth",**common)
P=w.ports.ports["dartmouth"]; A=P.anchorage.position; rocks={i:w.chart.features[i].position for i in ("the-blackstone-dartmouth","the-homestone")}; near={i:9e9 for i in rocks}; t=time.time(); up=None; least=99.; dr=float(w.ship.hull.spec.draught_m); n=0; ag=0; pil=False; conn=False; outd=0
for i in range(int(hrs*60)):
    w.run(60)
    for k,p in rocks.items(): near[k]=min(near[k],bd(w.position,p)[1])
    d=w.chart.depth_at(w.position); 
    if d is not None: least=min(least,d+w.tide_height_m-dr)
    ev=list(w.log)[n:]; n+=len(ev)
    for e in ev:
        if e.kind=="ship.aground": ag+=1; fa=globals().get("fa") or (e.tick,str(w.position),e.text[:140])
        pil|=e.kind=="port.pilot_aboard"; conn|="has the conn" in e.text or "pilot's conn" in e.text or "pilot take" in e.text.lower()
        if e.kind=="ship.brought_up" and up is None: up=(round(e.tick/3600,1),round(bd(w.position,A)[1]),round(bd(w.position,P.outer_road.position)[1]))
    outd=max(outd,bd(w.position,A)[1]/1852)
    if ag>3: break
fig=regimes.figures_of_ship(w.ship); circ=regimes.on_her_circle(w.chart,w.tide,w.position,fig)[0] if up else None
print("END",TREE,sh,hr,wind,way,"| brought up (h, m from anchorage, m from the Range)",up,"| now %.2f nm off"%(bd(w.position,A)[1]/1852),"farthest %.1f"%outd,"| aground",ag,globals().get("fa"),"| pilot",pil,"| Blackstone %.0f m Homestone %.0f m"%tuple(near.values()),"| least under keel %.1f"%least,"| circle at lowest",circ and round(circ,1),"| state",getattr(w.captain,"state",None) if hasattr(w,"captain") else None,"%.0f s"%(time.time()-t))
