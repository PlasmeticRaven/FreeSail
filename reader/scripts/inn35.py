from in35 import *
def inner(port,start,head,wind,near,mark=True,kn=14,hour=9,secs=5400,tag="",limit=200):
    swap(port,copy_of(port,near,None,mark)); w=world(port,start,wind,kn,"schooner",hour,head=head,region="channel-west"); c=w.captain; pt=w.dealings.ports[port]
    w.dealings._tick_pilot=lambda *a,**k: None
    w.submit("set plain sail"); c.set_intent(f"run home to {pt.name}"); w.run(61); PL=C.Planner(w); inn=PL._port_track(pt,"in"); 
    if inn[0].kind!="road": inn=[PL._port_track(pt,"from_sea")[-1],*inn]
    c.legs,c.leg_i=inn,1; c._reload_leg_book(); c._shape_leg(); tr=[]; end="time out"; t0=time.time()
    for _ in range(secs//10):
        w.run(10); tr.append((w.clock.tick,w.position,c.leg_i))
        if w.ship.extra.get("aground"): end="AGROUND"; break
        if w.at_anchor: end="at anchor %.2f from the anchorage"%nm(w.position,pt.anchorage.position); break
        if time.time()-t0>limit: end="my limit"; break
    print(f"IN {tag} {port} wind {wind} figure {near}: {end} at {w.clock.tick}; state {c.state} leg {c.leg_i}/{len(c.legs)}")
    for i,l in enumerate(inn[1:],1):
        n=min((nm(p,l.position),t) for t,p,_ in tr); f=next(((t,nm(p,l.position)) for t,p,li in tr if li>i),None); print(f"      {i}:{l.kind}/{l.reached_nm:g} near {n[0]:.2f}@{n[1]}",f"passed@{f[0]} {f[1]:.2f} off" if f else "NOT PASSED")
    for e in list(w.log):
        if e.tick>61 and (e.text.startswith("Shaped a course") or e.kind=="ship.aground" or e.kind=="order.accepted" and ("anchor" in e.text or "conning" in e.text)): print("       ",e.tick,e.text[:150])
near=None if sys.argv[2]=="-" else float(sys.argv[2])
P0={"falmouth":[(Position(50.1249,-5.035),10,"from the road"),(Position(50.1440,-5.0170),350,"set past the mark to the east")],"dartmouth":[(Position(50.3305,-3.5520),310,"off the Range")],"st-marys":[(Position(49.893,-6.323),340,"off the Sound")]}[sys.argv[1]]
for st,hd,tag in P0:
    for wd in sys.argv[3].split(","):
        try: inner(sys.argv[1],st,hd,float(wd),near,tag=tag)
        except Exception:
            import traceback; traceback.print_exc(limit=-3,file=sys.stdout)
        sys.stdout.flush()
