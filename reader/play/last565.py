"""c70e58a40, the delta: the far mark and the one alongside; the Dane and then the enemy; one enemy alone, and a chase; the friend who comes to lie on the enemy's old line; words given late. Plays, reads and prints."""
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import g565 as G, fight as F
from g565 import say,begin,FR,BR,DAN,CON,SQ,ENG
from freesail.combat.guns import battery_of
from dataclasses import replace
c=sys.argv[1]
def put(w,name,brg,cables):
    from freesail.world.geo import destination
    v=next(v for v in F.sails(w) if v.name==name)
    try: v.position=destination(w.position,brg,cables*185.2)
    except Exception as e: print("put:",e)
if c=="far":
    for d,sec in ((20,3),(12,5),(9,5),(40,2)):
        w=begin("f1",FR(d,250),FR(sec,235,"Sibylle")); w.run(60); say(w,"engage the farther frigate to starboard",ENG,"lay her aboard: the frigate","lay her aboard","engage her to starboard","engage the nearer frigate to starboard","engage the ship to starboard","lay her aboard")
if c=="dane":
    w=begin("n3",DAN(4,225),FR(40,200)); w.run(60); say(w,ENG,ENG)
    for _ in range(40):
        w.run(60)
        if F.w_dist(w,F.sails(w)[1])<1500: break
    print("  ",F.truth(w)); say(w,ENG,"lay her aboard: the frigate","lay her aboard","engage the French frigate to starboard",ENG,"lay her aboard")
if c=="one":
    w=begin("one",FR(10,250))
    for m in range(40):
        w.run(60)
        if m%4==0: say(w,*((ENG,) if m%8 else ("give chase to the frigate","lay her aboard: the frigate","engage the enemy to starboard" ,"lay her aboard","engage "+(F.line(w,"Gloire") or "her")+" to starboard")))
if c=="old":
    for en in ("shown","British"):
        for t in ("line","nowhere","quarter"):
            w=begin("o3",FR(6,240,c=en),BR(12,300)); w.run(60); L=F.line(w,"Gloire"); print("   the line read:",L); pg,pl=[next(v for v in F.sails(w) if v.name==n) for n in ("Gloire","Lively")]
            a=pg.position; pg.position,pl.position=pl.position,a; w.run(60); print("   now:",F.truth(w)[:330])
            q=L if t=="line" else L.split(", distant")[0] if t=="nowhere" else L.split(", bearing")[0]
            say(w,f"engage {q} to starboard",f"lay her aboard: {q}")
if c=="late":
    w=begin("l1",FR(6,240),BR(7,250)); w.run(60); say(w,ENG); L=F.line(w,"Gloire"); w.run(240); print("  ",F.truth(w)[:300]); say(w,f"engage {L} to starboard",ENG)
    w=begin("l2",FR(6,240),BR(7,250)); w.run(60); say(w,ENG); w.run(420); print("  ",F.truth(w)[:300]); say(w,f"engage {L} to starboard",ENG,"engage the nearer frigate to starboard")
if c=="farfriend":
    for near,tl in ((BR,""),(CON,SQ),(DAN,"")):
      for d in (20,30,45):
        w=begin("ff2",near(3,240),FR(d,250),tail=tl); w.run(60); print("   told:",[(i["relative"],i["estimate"],i.get("known"),i.get("nation")) for i in w.readings["strangers"]["items"]])
        for o in (ENG,"engage the farther frigate to starboard","lay her aboard: the farther frigate","engage "+(F.line(w,"Gloire") or "the far sail")+" to starboard"):
            battery_of(w.ship).target=None; say(w,o)
