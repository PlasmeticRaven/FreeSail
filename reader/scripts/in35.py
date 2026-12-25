from s35 import *
def coming(port,start,head,wind,near,mark=True,ship="schooner",kn=14,hour=9,secs=10800,nopilot=True,dest=None,limit=300,minute=0,legs_from=None):
    swap(port,copy_of(port,near,None,mark)); w=world(port,start,wind,kn,ship,hour,head=head,region="channel-west",minute=minute); c=w.captain; pt=w.dealings.ports[port]
    if nopilot: w.dealings._tick_pilot=lambda *a,**k: None
    w.submit("set plain sail"); c.set_intent(dest or f"run home to {pt.name}"); w.run(60)
    inn=C.Planner(w)._port_track(pt,"in"); D=[f for f in w.chart.dangers_near(start,9000)] if hasattr(w.chart,"dangers_near") else []
    tr=[]; end="time out"; t0=time.time(); lay=[]
    for _ in range(secs//10):
        w.run(10); tr.append((w.clock.tick,w.position,c.leg_i,None,c.state,False))
        if w.ship.extra.get("aground"): end="AGROUND"; break
        if w.at_anchor: end="at anchor %.2f from the anchorage"%nm(w.position,pt.anchorage.position); break
        if time.time()-t0>limit: end="my limit"; break
    L=c.legs; print(f"IN {port} wind {wind} {kn}kn {ship} figure {near}{'' if mark or port!='falmouth' else ' no mark'}: {end} at {w.clock.tick}; state {c.state} leg {c.leg_i}/{len(L)}")
    for i,l in enumerate(L):
        if l.reached_nm<=0.5 or l.kind=="road":
            n=min((nm(p,l.position),t) for t,p,*_ in tr); f=next(((t,nm(p,l.position)) for t,p,li,*_ in tr if li>i),None); print(f"      {i}:{l.kind}/{l.reached_nm:g} {l.words[:24]} near {n[0]:.2f}@{n[1]}",f"passed@{f[0]} {f[1]:.2f} off" if f else "NOT PASSED")
    for e in w.log:
        if e.text.startswith("Shaped a course") or e.kind in ("ship.aground","captain.plan") or "come to an anchor" in e.text and e.kind=="order.accepted": print("       ",e.tick,e.kind,e.text[:165])
    return w
if __name__=="__main__":
    port=sys.argv[1]; near=None if sys.argv[2]=="-" else float(sys.argv[2]); mk=sys.argv[3]=="1"
    st={"falmouth":(Position(50.10,-5.02),345),"dartmouth":(Position(50.325,-3.49),290),"st-marys":(Position(49.865,-6.302),340)}[port]
    for wd in sys.argv[4].split(","):
        try: coming(port,*st,float(wd),near,mk)
        except Exception as e:
            import traceback; traceback.print_exc(limit=-3,file=sys.stdout)
        sys.stdout.flush()
