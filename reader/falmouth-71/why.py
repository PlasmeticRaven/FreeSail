# ruff: noqa
"""The pilot's frigate from the east in a south wind: every order of his and where she is, minute by minute. argv: hour [every seconds]"""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open(sys.path[0]+"/sail.py").read().split('if __name__')[0])
la,lo,hd=FROM["east"]; w=world_at({"lat_deg":la,"lon_deg":lo},ship=FRIGATE,heading=hd,speed=3.,start=datetime(1805,6,12,int(A[0]),30),wind=180.,nation="britain"); _pilot_aboard(w); w.submit("set plain sail"); print(w.submit("let the pilot take her in").text); print("track",[(m[0],getattr(m[1],'lat_deg',m[1]),getattr(m[1],'lon_deg','')) for m in w.dealings.conn_track]); n=0; R=w.chart.feature("black-rock-falmouth").position
for k in range(600):
    w.run(20); p=w.position
    L=list(w.log)[n:]; n=len(w.log); near=nm(p,R)*1852
    for e in L:
        if e.kind.startswith("port") or ("The pilot" in e.text) or e.kind in("ship.aground","helm.steady"): print(f"  {k/3:.1f}m {e.text[:165]}")
    if k%6==5 and near<3200: print(f"{k/3:.1f}m at {p.lat_deg:.4f} {p.lon_deg:.4f} rock {near:.0f} m brg")
    if events(w,"ship.aground") or events(w,"ship.anchored") or events(w,"port.pilot_berth"): break
