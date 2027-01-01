"""V59: the last course given, where the captain is not the only one who gives them: the officer with the deck, the pilot, a squadron astern. officer|pilot|squadron, from a tree's root."""
import sys; sys.path[:0]=[__file__.rsplit("/",1)[0],__file__.rsplit("/",1)[0]+"/../p56"]; WHO=sys.argv[1]; sys.argv=[sys.argv[0],"none"]
from cap import *; G=WHO
from freesail.agents import tools
def log(w,n): 
    for x in dict.fromkeys((e.tick,e.text[:190]) for e in list(w.log)[n:] if e.kind in("ship.wore","ship.tacked","ship.aground","work.belayed","helm.course_given") or "not wanted" in e.text or "conn" in e.text[:60]): print("     ",*x)
if G=="officer":
    from tests.test_ship_lost_in_the_replay import _held_by
    for q in (["C steer SE by S",45,"C you may steer W by N",1,"O steer W by N",0],["C steer SE by S",45,"C you may steer W by N",1,"O steer W by N",30,"C steer SSE",0],["C heave the log",1,"C you may steer SE by S",1,"O steer SE by S",20,"C steer W",0],["C heave the log",1,"C steer SE by S",10,"C you may steer S by E",1,"O steer S by E",0]):
        w=sea(); h=_held_by(w,"officer of the watch","our officer"); print(w.submit("you have the deck").text[:80]); n=len(w.log); print("##",q)
        for o,d in zip(q[::2],q[1::2]):
            who,t=o[0],o[2:]; r=w.submit(t).text if who=="C" else tools.call(w,"officer of the watch","submit_order",{"text":t}); print("   >",o,"|",str(r)[:210]); w.run(d)
        w.run(1500); s=state(w); print("   ENDS",s["helm"],s["target"],s["head"],s["tack"],s["queue"]); log(w,n)
if G=="pilot":
    for q in (["C steer SE by S",60,"P",0],["P",60,"C steer SE by S",60,"P",0],["C steer SE by S",60,"C steer SW",30,"P",0]):
        w=scene(); from tests.test_ports import _pilot_aboard; _pilot_aboard(w); n=len(w.log); print("##",q)
        for o,d in zip(q[::2],q[1::2]):
            r=w.submit("let the pilot take her out").text if o=="P" else w.submit(o[2:]).text; print("   >",o,"|",r[:220]); w.run(d)
        w.run(1500); s=state(w); print("   ENDS",s["helm"],s["target"],s["head"],s["tack"],s["queue"],"AGROUND" if events(w,"ship.aground") else ""); log(w,n)
        print("      pilot's orders:",[(e.tick,e.text[:100]) for e in list(w.log)[n:] if e.text.startswith("The pilot:")][:8])
for SC in (("data/scenarios/convoy.yaml","data/scenarios/squadron.yaml") if G=="squadron" else ()):
    print("#####",SC)
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    sf=load_scenario(sys.argv[0] and sys.argv[1] if False else SC); w=make_scenario_world(sf); begin(w,sf); w.run(600); n=len(w.log); wd=math.degrees(w.wind.direction_from)%360; h=math.degrees(w.ship.dyn.heading)%360; print("wind",round(wd),"head",round(h),w.ship.dyn.tack,[(v.name,v.crew is not None,round(v.heading_deg)) for v in w.vessels.vessels])
    sg=1 if ((h-wd+180)%360-180)>0 else -1; a=(wd-sg*70)%360; b=(wd-sg*110)%360; c=(wd+sg*80)%360
    print(w.submit("make the signal to tack in succession").text[:160]); w.run(60)
    for x,d in ((a,60),(c,40),(b,0)): print("   >",round(x),w.submit(f"steer {x:.0f}").text[:230]); w.run(d)
    for m in range(4): w.run(600); print("  ",(m+1)*10,"min: ours",state(w)["head"],state(w)["target"],[(v.name,round(v.heading_deg)) for v in w.vessels.vessels])
    log(w,n); [print("   ",v.name,[(e.tick,e.text[:130]) for e in v.crew.log if e.kind in("work.belayed","ship.tacked","ship.wore","helm.course_given")][:5]) for v in w.vessels.vessels if v.crew is not None]
