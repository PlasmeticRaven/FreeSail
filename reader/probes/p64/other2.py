"""V63: an errand out to a ship, the kedge, and a tow as the sea gets up; by 'come alongside' from a ship that has gone down. from a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); from caught import *
from freesail.world.water import water_of
CONS='ship: a merchant brig "Fair Trader" of Britain at 49 18 N 5 53.6 W, bound for Falmouth, intent: bound for Falmouth'
part=sys.argv[1]
if part=="errand":
  for ship,wind,wait in (("cutter",30.0,5),("cutter",24.3,300),("frigate-36",43.0,3600)):
    w=make(ship,wind); w.run(wait); own=w.own; s=sea_of(w); print("==",ship,wind,"kn sea",s.state,round(s.height_m,2))
    t=w.world_order(CONS); print("  ",t.text[:150]); w.run(2); mate=[p.name for p in own.people.people if p is not own.people.captain][0]
    from freesail.world.geo import destination
    v=w.vessels.find("Fair Trader"); v.position=destination(w.position,0.0,500.0)
    say(w,f"send the boat to the Fair Trader with {mate}",300); say(w,f"send the boat to the Fair Trader for {mate}",200)
    for k in range(30):
        w.run(60)
        if k in (10,20,29): print("   ",w.clock.tick,round(sea_of(w).height_m,2),sea_of(w).state,"away",own.dealings.boat.away,own.dealings.boat.phase)
    print(*[(e.tick,e.kind,e.text[:170]) for e in own.log if "boat" in e.kind],sep="\n    ")
if part=="kedge":
    w=make("frigate-36",43.0); w.run(3600); own=w.own; print("sea",sea_of(w).state); say(w,"drop anchor"); w.run(900); say(w,"lay out the kedge to the NE"); w.run(3600); print(*[(e.tick,e.kind,e.text[:200]) for e in own.log if any(x in e.text.lower() for x in("kedge","launch"))],sep="\n    ")
if part=="tow":
    w=make("frigate-36",1.0); w.run(60); own=w.own; say(w,"tow her with the boat to the NE"); w.run(600); import dataclasses
    sea=own.sea; r=type(sea).reading; 
    for st in ("short","heavy","very heavy"):
        sea.reading=lambda st=st: dataclasses.replace(r(sea),state=st,words=f"a {st} sea"); w.run(780); print("  ",st,"tow on",own.dealings.boat.away,own.dealings.boat.lost,w.ship.dyn.speed)
    print(*[(e.tick,e.kind,e.text[:200]) for e in own.log if "boat" in e.kind or "launch" in e.text.lower()],sep="\n    ")
if part=="sunk":
    w=make("frigate-36",43.0); w.run(3600); own=w.own; st=water_of(own.ship); st.tons=1e5; w.run(5); say(w,"go to the launch"); b=w.own; w.run(120); say(w,"come alongside"); w.run(900)
    print("own",w.own.ship.name,"captain",own.people.captain.name,own.people.captain.dead,"lost",own.dealings.boat.lost); print(*[(e.tick,e.kind,e.text[:200]) for e in own.log if "boat" in e.kind][-4:],sep="\n    ")
    for o in ("go to the launch",): say(w,o)
if part=="adrift":
    w=make("frigate-36",5.0); w.run(60); own=w.own; say(w,"cut the launch adrift"); say(w,"go to the jolly boat"); say(w,"go to the barge")
