"""A prize taken by our boat, manned, lent to, called back from, sent in, judged; every man counted by birth at each step. prizein.py boat|home"""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from hands import *; import fight as F
def books(w):
    c=collections.Counter()
    for h in w.hulls.values():
        if ":" in str(h.id): continue
        for x in getattr(crew(h),"sailors",()): c[h.ship.name+("" if not getattr(x,"books","") else " (books of "+x.books+")")]+=1
    return dict(c)
def own(w,men): at=heads(w); return dict(collections.Counter(at[id(x)][0].split(" ")[0] if at.get(id(x)) else "GONE" for x in men))
def step(w,t,A,B):
    print("  --",t,"tick",w.clock.tick,"| ours by birth",own(w,A),"| hers by birth",own(w,B),"| books",books(w),"| twice",len(count(w)[2])); print("      ",w.submit("the prize").text[:230],"|",w.submit("the prisoners").text[:200])
if __name__=="__main__" and sys.argv[1]=="boat":
    from beside_of import beside
    w,v,j=beside("a merchant brig","Fly","France"); A=list(crew(w.players).sailors); B=list(crew(j).sailors); t0=w.clock.tick; step(w,"begin",A,B)
    v.struck=True; w.run(30); o(w,"take possession of her")
    for m in range(40):
        w.run(60); 
        if m%8==7: step(w,f"{m+1} min",A,B)
    for t in ("the prize","send the boat to the Fly with six hands","send the boat to the Fly for our hands","send the boat to the Fly with twelve hands","take the prisoners aboard"): o(w,t); w.run(2400); step(w,"40 min after: "+t,A,B)
    p="/tmp/claude-0/s/268865888708/scratchpad/pz-mid.json"; replay.save_to_file(w,p); from freesail.api.session import ship_factory
    for road in ("checkpoint",replay.BY_ACTS): 
        x=replay.load_report(p,ship_factory)[0] if road=="checkpoint" else replay.replay(replay.load_file(p),ship_factory,road=road); print("   saved and opened by",road,books(x),x.submit("the prize").text[:120])
    log(w,t0)
if __name__=="__main__" and sys.argv[1]=="home":
    from freesail.world.scenarios import begin,load_scenario,make_scenario_world
    sf=load_scenario("data/scenarios/prize-home.yaml"); sf.scenario.position={"lat_deg":49.98,"lon_deg":-4.965}; sf.scenario.ships[0]["position"]={"lat_deg":49.976,"lon_deg":-4.961}; sf.scenario.business="off"; w=make_scenario_world(sf); begin(w,sf); w.run(60)
    A=list(crew(w.players).sailors); w.run(61); B=[]; t0=w.clock.tick; step(w,"taken",A,B); o(w,"send the boat to the Deux Freres with six hands"); w.run(1800); step(w,"six more",A,B)
    o(w,"fill away"); o(w,"shape a course for Falmouth")
    seen=0
    for h in range(60):
        w.run(1800); 
        if h%4==3: step(w,f"{(h+1)/2:.0f} h",A,B)
        for e in w.players.log[seen:]:
            if any(x in e.text for x in ("prize","Deux","court","hands of ours","came home","agent")) and e.tick>t0: print("       log",e.tick,e.text[:220])
        seen=len(w.players.log)
        if any("condemned" in e.text or "sentence" in e.text for e in w.players.log): break
    step(w,"end",A,B); print("    ",w.submit("the purse").text[:200])
