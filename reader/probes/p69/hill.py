"""V68: a light behind a hill by night, near and far, moon and none; by day the same."""
from shot import *
f=CH.features
for k in ("portland-high-light","portland-low-light","lizard-lights","st-agnes-light","needles-cliff-light"):
    x=f[k]; print(k,x.position.lat_deg,x.position.lon_deg,x.height,x.lit)
road=Position(50.575,-2.415)
for name,when in (("day",datetime(1805,6,14,11,0)),("night",datetime(1805,6,14,23,30)),("moon",datetime(1805,6,11,23,30))):
    w=world(road,when); s=served(w); I=ids(w)
    print(name,w.daylight,"moonlit",w.lookout.moonlit,"ground between max",round(max(CH.height_at(Position(road.lat_deg+(f["portland-high-light"].position.lat_deg-road.lat_deg)*t/40,road.lon_deg+(f["portland-high-light"].position.lon_deg-road.lon_deg)*t/40)) or 0 for t in range(41))) if hasattr(CH,"height_at") else "?",{k:(v.body,v.burning) for k,v in I.items()},"rings",[r["half_m"] for r in s["rings"]])
    shot(w,f"portland-{name}",f["portland-high-light"].position); shot(w,f"portland-{name}-glass",f["portland-high-light"].position,"low")
