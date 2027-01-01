"""One of hers in her own boat when she founders; people in a prize; the ship ends by the game's own functions. Reads and prints."""
import os,sys; sys.path.insert(0,os.getcwd())
from tests.test_known_by_their_ship import two_frigates
from freesail.world import crews as K
from freesail.world.water import WaterState
def ppl(w,t):
    print(" ",t,"tick",w.clock.tick); 
    for p in w.registry.persons():
        if p.home!=w.players.id and (p.hull!=p.home or p.where in("boat",)): print("     ",p.name,p.role,"home",p.home,"hull",p.hull,"where",p.where,"dead",getattr(p,"dead",0))
    print("      hulls",sorted(w.hulls),"her persons left",len([p for p in w.registry.persons() if p.home!=w.players.id]),"| lost", w.registry.__dict__.get("lost_ships"))
def founder(w,v,h):
    h.water.state = h.water.state; h.water._founder(WaterState()) if False else v.__setattr__("done",True); K.release_done(w)
for how in ("in the boat","aboard us"):
    w,v,h=two_frigates(); print("==",how)
    with w.as_hull(h): e=h.submit("send the boat to the Amazon with the boatswain and the gunner") ; print("  ",e.kind,e.text[:120])
    w.run(100 if how=="in the boat" else 1400); ppl(w,"before")
    with w.as_hull(h): h.water._founder(WaterState(), w.clock.tick)
    w.run(70); ppl(w,"she founders"); w.run(1500); ppl(w,"25 minutes on")
    for e in w.players.log:
        if e.tick>=w.clock.tick-1510 and any(s in e.text for s in ("boat","Lynx","boatswain","founder","sunk","aboard")): print("     log",e.tick,e.kind,e.text[:170])
    print("     who is aboard:", w.submit("who is aboard").text[-420:])
    if how=="in the boat":
        for t in ("where is Mr Walker","send for Mr Walker","send the boat to the Lynx for Mr Walker"): print("    ",t,"->",w.submit(t).text[:260])
        for t in ('person: "Mr Walker" goes on deck','person: "Mr Walker" comes aboard'): print("    ",t,"->",w.world_order(t).text[:260])
        w.run(120); print("    ",w.submit("where is Mr Walker").text[:200])
