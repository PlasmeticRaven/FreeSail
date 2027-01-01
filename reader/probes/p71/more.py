from gs import *
from freesail.api import queries
w=world("frigate-36",when=datetime(1805,6,27,23,30)); w.run(5); shot(w,"m-night",deg=60)
w=world("frigate-36"); w.run(5)
for o in ("beat to quarters","cast loose the guns"): w.submit(o); w.run(900)
w.submit("run out the guns"); w.run(200); shot(w,"m-tops",deg=150,place="tops")
say(w,"secure the guns"); w.run(900); w.ship.dyn.u=w.ship.dyn.speed=0; own=w.own; say(w,"go to the launch"); w.run(61)
if w.own is not own:
    s=queries.snapshot(w); S=s.get("ships") or []; print([(round(x["range_m"]),x["snap"].get("carriages")) for x in S])
    if S: shot(w,"m-boat",deg=math.degrees(math.atan2(S[0]["at"][1],S[0]["at"][0]))%360,place="stern sheets")
for s,d in (("privateer-schooner",20),("three-decker",60),("xebec",60)):
    w=world(s); w.run(5); shot(w,"m-"+s,deg=d)
