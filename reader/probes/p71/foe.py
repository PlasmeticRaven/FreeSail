"""V70: a frigate beam on at each distance, her ports shut and open, colours true and false; what is served of her and what the glass shows. from a tree's root."""
from gs import *; from freesail.api import queries; import json
def go(nation,show,dist,open_,when=datetime(1805,6,14,10,0),file="frigate-36",tag=""):
    at=destination(AT,90.0,dist)
    w=world(when=when); w.vessels.serial+=1
    from freesail.world.ships import vessel_from_spec
    spec={"description":"frigate","name":"Medusa","nation":nation,"position":at,"goal":"patrolling off the Wolf within 4 miles","colours":show,"crewed":True}
    try: v=vessel_from_spec(w,spec,w.vessels.serial)
    except Exception as e: spec.pop("crewed"); v=vessel_from_spec(w,spec,w.vessels.serial)
    w.vessels.add(v); w.run(1)
    if v.crew is None:
        from freesail.world.crews import promote
        promote(w,v)
    w.run(60); c=v.crew
    if open_:
        for o in ("beat to quarters","cast loose the guns"): c.submit(o); w.run(900)
        c.submit("run out the guns"); w.run(600)
    v.position=at; c._position=at; setattr(c.ship.dyn,"psi",0.0)
    w.ship.dyn.u=w.ship.dyn.speed=0; w.run(1); w._position=AT
    s=queries.snapshot(w); S=[x for x in s["ships"]]; 
    for x in S: print(tag,nation,"shows",show,"range",round(x["range_m"]),"carriages",x["snap"].get("carriages"),"guns",len(x["snap"]["guns"]),{g["state"] for g in x["snap"]["guns"]},"flags",[f.get("nation") for f in x["snap"].get("flags",[])],"made out",w.lookout.made_out(v.id),flush=True)
    b=math.degrees(math.atan2(S[0]["at"][1],S[0]["at"][0])) if S else 90
    return w,b%360
if __name__=="__main__":
    for d,o in ((120,True),(300,True),(800,True),(1450,True),(1600,True),(400,False)):
        w,b=go("france","british",d,o); shot(w,f"foe-{d}-{'open' if o else 'shut'}",deg=b,glass="none" if d<200 else "low" if d<500 else "high")
