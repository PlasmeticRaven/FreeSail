"""Behind Pendennis and out again. land2.py SCENE"""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from land import *
SQ="squadrons:\n  - {id: channel, name: the Channel squadron, kind: squadron, commander: the ship, members: [the ship, medusa], formation: line abreast, interval_cables: 4}\n"
def scene(nm="pend",start="1805-06-12T10:00",ships=None,pos=(50.149,-5.032),**k):
    ships=ships or [("Medusa","frigate","britain",(50.118,-5.000),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",270,", squadron: channel"),("Gloire","frigate","france",(50.110,-4.995),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",90),("Fly","brig-sloop","france",(50.104,-4.990),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",90)]
    return begin(nm,pos,(0,12),ships,orders=("let go the best bower",),start=start,extra=SQ,**k)
def go(w,name,course): e=w.world_order(f'ship "{name}": order steer {course}'); print("    [world]",w.clock.tick,name,course,"->",e.text[-110:])
def st(w):
    L=w.players.lookout if hasattr(w.players,"lookout") else w.lookout
    return [(i["id"],i.get("relative"),i.get("estimate")) for i in w.readings["strangers"]["items"] if "pilot" not in str(i["id"])],sorted(getattr(w.lookout,"_shut_in",{}))
def asks(w): say(w,"the strangers","the bearing of the Medusa","where is the Medusa","give chase to the frigate","the glass on the brig","make the private signal","engage the brig to larboard","hail the brig: What ship is that?","send the boat to the Medusa","lay her aboard: the brig")
if __name__=="__main__":
    c=sys.argv[1]; w=scene(); w.run(60); print(where(w)); ks={}
    def on(w):
        for v in F.sails(w):
            if "pilot" in v.name.lower(): continue
            k=key(w,v.name)
            if ks.get(v.name)!=k: print("       key",w.clock.tick,v.name,ks.get(v.name),"->",k); ks[v.name]=k
    for n in ("Medusa","Gloire","Fly"): w.world_order(f'ship "{n}": order set plain sail'); go(w,n,"east")
    if c=="chase": run(w,300,on=on); say(w,"weigh anchor"); w.run(1200); say(w,"set plain sail","give chase to the brig")
    for k in range(10):
        run(w,600,on=on); print("   ..",w.clock.tick,where(w),st(w))
        if c=="ask" and k in (1,2,3): asks(w)
        if k==2:
            for n in ("Medusa","Gloire","Fly"): go(w,n,"west")
    if c=="med":
        for n in ("Medusa","Gloire"):
            h=next((h for h in w.hulls.values() if h.ship.name==n),None); v=next(v for v in F.sails(w) if v.name==n); print("##",n,"hull",h is not None,"brain",getattr(getattr(v,"brain",None),"state",None))
            for e in (h.log if h else []):
                if e.tick>=3000 and e.kind.startswith(("captain","squadron","signal","lookout.sail","nav.chase","helm.set")): print("     ",e.tick,e.kind,e.text[:190])
