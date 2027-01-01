# ruff: noqa
"""The merchant brig under a rules captain, from the south, wind SW, 11:30: her last forty minutes."""
import sys; sys.argv=["x"]; exec(open(sys.path[0]+"/sail.py").read().split('if __name__')[0])
la,lo,hd=FAR["south"]; w=world_at({"lat_deg":la,"lon_deg":lo},ship=BRIG,heading=hd,speed=3.,start=datetime(1805,6,12,11,30),wind=225.,nation="britain",intent="bound for Falmouth"); w.submit("set plain sail"); w.run(180*60); n=len(w.log); R=w.chart.feature("black-rock-falmouth").position
for k in range(200):
    w.run(60); p=w.position; 
    if k>10: print(f"{180+k+1}m {p.lat_deg:.4f} {p.lon_deg:.4f} rock {nm(p,R)*1852:.0f} m")
    for e in list(w.log)[n:]:
        if k>10 and (e.kind in("helm.set","helm.order","order.accepted","ship.aground","ship.anchored","captain.state","port.pilot_warns","lookout.danger","ship.wearing") or "account" in e.kind): print("    ",e.kind,e.text[:210])
    n=len(w.log)
    if events(w,"ship.aground") or w.at_anchor: break
