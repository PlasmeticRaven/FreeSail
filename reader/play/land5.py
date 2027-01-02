"""Does steering for a flagship behind a head bring a consort ashore? land5.py N : one group of starts."""
from land3 import *; from freesail.core import replay; from freesail.api.session import ship_factory
c=sys.argv[1]
ST={"falE":((50.149,-5.032),[(50.120,-4.965),(50.150,-4.975),(50.135,-4.990)]),
    "falS":((50.149,-5.032),[(50.110,-5.060),(50.095,-5.050),(50.118,-5.005)]),
    "lizW":((49.985,-5.165),[(49.980,-5.260),(50.010,-5.290),(49.955,-5.240)]),
    "lizE":((49.985,-5.240),[(49.985,-5.150),(50.020,-5.060),(49.960,-5.150)])}
if c in ST:
    us,them=ST[c]
    for wind in ((0,12),(90,12),(180,12),(250,13)):
        for at in them:
            try: w=begin("g-"+c,us,wind,[MED(at,90)],orders=("let go the best bower",),extra=SQ)
            except Exception as e: print("==",at,wind,"no start",str(e)[:90]); continue
            w.run(60); h=next((h for h in w.hulls.values() if h.ship.name=="Medusa"),None); d=[where(w)]
            if h is None: print("==",c,at,wind,"not crewed, too far off"); continue
            for k in range(6): w.run(1800); d.append(where(w))
            bad=[(e.tick,e.kind,e.text[:110]) for e in h.log if e.kind.startswith(("ship.aground","ground","ship.struck")) or "aground" in e.text or "takes the ground" in e.text][:3]
            lost=sum(e.kind=="station.lost" for e in h.log)
            print("==",c,"she at",at,"wind",wind,"| lost words",lost,"|",[x.replace("Medusa ","") for x in d],"| ASHORE" if bad else "| clear",bad); sys.stdout.flush()
if c=="save":
    w=begin("sv5",(50.149,-5.032),(0,12),[MED((50.120,-4.965))],orders=("let go the best bower",),extra=SQ); w.run(2400); import tempfile; p=tempfile.mktemp(suffix=".json"); replay.save_to_file(w,p)
    def rest(x): x.run(3600); return x.log.digest()[:16],where(x),[h.log.digest()[:12] for h in x.hulls.values()]
    a=rest(w); print("played on",a)
    for r in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS): x=replay.load_report(p,ship_factory)[0] if r=="checkpoint" else replay.replay(replay.load_file(p),ship_factory,road=r); b=rest(x); print(r,b==a,b)
if c=="why":
    for at,wind,T in (((50.135,-4.990),(180,12),1500),):
        w=begin("why",(50.149,-5.032),wind,[MED(at,90)],orders=("let go the best bower",),extra=SQ); w.run(60); h=next(h for h in w.hulls.values() if h.ship.name=="Medusa")
        while w.clock.tick<T: w.run(60); print(w.clock.tick,where(w),"head %.0f"%(h.ship.heading*57.2958%360),"seen from her" if not getattr(w.vessels,"shut_in",lambda *a:0)(w,h.position,40.0,"the ship") else "hidden",h.position.lat_deg.__round__(4),h.position.lon_deg.__round__(4)) if w.clock.tick%120==0 or w.clock.tick<700 else None
        for e in h.log:
            if e.kind.startswith(("station","ship.aground","captain","land","order","helm","squadron","sail.")): print("   ",e.tick,e.kind,e.text[:230])
