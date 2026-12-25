"""departures and new orders when the channel's mark is behind her"""
from s35 import *
def renew(w,c,second):
    if second=="CARRY": print("  ",w.submit("steer SSE").text[:90]); w.run(60); print("  ",w.submit("captain: carry on").text[:120])
    else: c.set_intent(second)
def under(near,start,head,wind,first,second,when,mark=True,anchor=False,port="falmouth",secs=5400,tag="",kn=14):
    swap(port,copy_of(port,near,near,mark)); w=world(port,start,wind,kn,head=head,region="channel-west"); c=w.captain; w.run(10)
    if anchor: w.submit("let go the best bower"); w.run(300)
    else: w.submit("set plain sail"); w.run(120)
    c.set_intent(first); M=C._mark(w,CH)[1]; R=w.chart.find_feature("the Black Rock").position; tr=[]; t2=None; end="time out"
    def went(): return {"start to mark":f"{nm(start,M):.2f}"}
    for i in range(secs//10):
        w.run(10); tr.append((w.clock.tick,w.position,c.leg_i,[l.kind for l in c.legs]))
        if when and t2 is None and when(w,M): t2=w.clock.tick; p2=w.position; renew(w,c,second)
        if w.ship.extra.get("aground"): end="AGROUND"; break
        if nm(w.position,M)>4: end="four miles off"; break
    print(f"== {tag} figure {near} wind {wind}: {end} at {w.clock.tick}; mark {went()}; new orders at {t2} {'%.2f from the mark, lat %.4f'%(nm(p2,M),p2.lat_deg) if t2 else ''}")
    since=t2 or 0; nn=[p for t,p,*_ in tr if t>=since]; top=max(nn,key=lambda p:p.lat_deg); print(f"   from lat {nn[0].lat_deg:.4f}, farthest north after it {top.lat_deg:.4f} ({(top.lat_deg-nn[0].lat_deg)*60:.2f} miles back in); nearest the rock {min(nm(p,R) for p in nn):.2f}")
    for e in w.log:
        if e.tick>=since and (e.kind=="captain.plan" or e.text.startswith("Shaped a course") or e.kind in("ship.under_way","ship.aground")): print("     ",e.tick,e.kind,e.text[:170])
    return w
if __name__=="__main__":
    near=None if sys.argv[1]=="-" else float(sys.argv[1]); mk=sys.argv[2]=="1"
    k=sys.argv[3]
    if k=="road": under(near,Position(50.1249,-5.035),0,270,"bound for Brest",None,None,mk,True,tag="weighs from the outer road")
    if k=="new": under(near,Position(50.1631,-5.0345),0,315,"bound for Brest","bound for Plymouth",lambda w,M:w.position.lat_deg<50.135,mk,True,tag="new orders past the mark")
    if k=="carry": under(near,Position(50.1631,-5.0345),0,270,"bound for Brest","CARRY",lambda w,M:w.position.lat_deg<50.135,mk,True,tag="the player has the deck a moment past the mark, then carry on")
    if k=="newN": under(near,Position(50.1631,-5.0345),0,270,"bound for Brest","bound for Plymouth",lambda w,M:w.position.lat_deg<50.135,mk,True,tag="new orders past the mark")
