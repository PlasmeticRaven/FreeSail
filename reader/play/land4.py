import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from land import *; from land2 import SQ,go,st
from land3 import MED,hl
c=sys.argv[1]
def nav(w): nv=w.ship.extra.get("navigation") or {}; lk=w.players.lookout; return sorted(getattr(lk,"_chases",{}) or {})
def helm(w): return w.readings.get("helm") if isinstance(w.readings,dict) else w.readings["helm"]
def chase(start="1805-06-12T10:00",other=True,lights=""):
    sh=[("Fly","brig-sloop","france",(49.948,-5.190),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",60)]
    if other: sh.append(("Nancy","merchant brig","britain",(49.920,-5.235),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",60))
    return begin("ch",(49.958,-5.265),(290,12),sh,orders=("set plain sail","steer east by south"),head=100,start=start)
if c=="chase":
    w=chase(); w.run(60); print("==",where(w)); go(w,"Fly","north north east"); go(w,"Nancy","east"); w.run(120); say(w,"give chase to the brig" if 0 else "give chase to "+(F.line(w,"Fly") or "the brig")); print("  chased",nav(w)); asked=0
    for k in range(60):
        run(w,120); hid=sorted(getattr(w.players.lookout,"_shut_in",{}))
        if k%5==4 or (hid and asked<3): print("   ..",w.clock.tick,where(w),"| helm",helm(w),"| chased",nav(w),"| shut in",hid)
        if hid and asked<3:
            asked+=1; say(w,*(("give chase","the strangers","what is the bearing of the chase","the chase") if asked==1 else ("give chase to the brig",) if asked==2 else ("the glass on the brig","the strangers")))
        if k==25: go(w,"Fly","south")
if c in("night","nightsig"):
    # anchored in the road; the consort lying to outside with her lights, in the open and then behind the head
    w=begin("n1",(50.149,-5.032),(0,12),[MED((50.128,-5.005))],orders=("let go the best bower",),extra=SQ,start="1805-06-12T22:30"); w.run(60); print("==",where(w),"daylight",getattr(w,"daylight",None)); say(w,"hoist the lights"); print("   ",w.world_order('ship "Medusa": order hoist the lights').text[-120:]); go(w,"Medusa","east")
    for k in range(9):
        run(w,600); print("   ..",w.clock.tick,where(w),st(w)); 
        if k in(0,1,2,5): say(w,"what is in sight"); say(w,"make the signal to tack"); 
        if k==2: go(w,"Medusa","west")
    hl(w,"Medusa",kinds=("signal","lookout.light","lookout.sail","captain.state"),most=30)
if c.startswith("chase2"):
    for first in (["give chase"],["give chase to the brig"],["what is the bearing of the chase","steer for the chase","lay her aboard","make her out"],[]):
        w=chase(); w.run(60); go(w,"Fly","north north east"); go(w,"Nancy","east"); w.run(120); say(w,"give chase to "+(F.line(w,"Fly") or "the brig"))
        while w.clock.tick<1080: w.run(60)
        print("== she is hidden:",where(w),sorted(getattr(w.players.lookout,"_shut_in",{})),"chased",nav(w)); say(w,*first); 
        while w.clock.tick<2160: w.run(60)
        print("   she is open again:",where(w),st(w),"chased",nav(w)); say(w,"what is the bearing of the chase","give chase")
if c.startswith("boat"):  # a boat sent to a ship who goes behind the head; a struck ship across the point
    hide=Position
    for what in ("goes","captain"):
        w=begin("b1",(50.1445,-5.030),(0,6),[("Juno","frigate","britain",(50.137,-5.018),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",90)],orders=("let go the best bower",)); w.run(60); print("==",what,where(w)); w.world_order('ship "Juno": order heave to'); w.run(240); print("  ",where(w))
        say(w,*(("send the boat to the Juno with the boatswain",) if what=="goes" else ("go to the boat","pull for the Juno","pull for the frigate"))); go(w,"Juno","east")
        t=w.clock.tick
        for k in range(12):
            w.run(600); print("   ..",w.clock.tick,where(w),st(w),"|",w.submit("the boat").text[:110]); 
            if w.players.dealings.boat is not None and not w.players.dealings.boat.away and k>3: break
        for h in w.hulls.values():
            for e in h.log:
                if e.tick>=t and e.kind.startswith(("boat","person","lookout.sail_lost")) and "ilot" not in e.text: print("      ",e.tick,f"[{h.ship.name}]",e.text[:190])
if c=="prize":
    from freesail.world import relations as R
    for where0 in ("open","behind"):
        fly=(50.120,-4.985) if where0=="behind" else (50.120,-5.010)
        w=begin("z1",(50.149,-5.032) if 0 else (50.131,-5.036),(0,12),[("Fly","merchant brig","france",fly,"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",90)],orders=("heave to",)); w.run(60); print("==",where0,where(w)); v=F.sails(w)[0]; v.struck=True; w.run(30); say(w,"take possession of her"); w.run(900); print("  ",where(w)); say(w,"take possession of her","the prize")
if c=="near":  # within a boat's pull, and the head between
    for job in ("boat","captain","prize"):
        enemy=job=="prize"; w=begin("x1",(50.1475,-5.0235),(0,8),[("Fly" if enemy else "Juno","merchant brig" if enemy else "frigate","france" if enemy else "britain",(50.1375,-5.012),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",90)],orders=("let go the best bower",)); n="Fly" if enemy else "Juno"; w.run(60); w.world_order(f'ship "{n}": order heave to'); print("==",job,where(w),st(w)); v=F.sails(w)[0]; w.run(60); t=w.clock.tick; print("    ",where(w),st(w))
        if enemy: v.struck=True; w.run(5); say(w,"take possession of her","take possession of the Fly")
        if job=="boat": say(w,"send the boat to the Juno with the boatswain","send the boat to the frigate with the boatswain")
        if job=="captain": say(w,"go to the boat","pull for the Juno","pull for the frigate")
        for k in range(6): w.run(600); print("   ..",w.clock.tick,where(w),st(w),"|",w.submit("the boat").text[:110],"|",w.submit("the prize").text[:80] if enemy else "")
        for h in w.hulls.values():
            for e in h.log:
                if e.tick>=t and e.kind.startswith(("boat","person","prize","lookout.sail")) and "ilot" not in e.text: print("      ",e.tick,f"[{h.ship.name}]",e.text[:190])
if c=="saves":
    from freesail.core import replay; from freesail.api.session import ship_factory; import tempfile,json
    from land2 import scene
    D="/tmp/claude-0/s/268865888708/scratchpad/ls/"; os.makedirs(D,exist_ok=True); tag=os.path.basename(os.getcwd())
    def rest(x): x.run(1500); return [(e.tick,e.text) for e in x.players.log if e.kind.startswith("lookout")],x.players.log.digest()[:16],{h.ship.name:h.log.digest()[:12] for h in x.hulls.values()},key(x,"Gloire")
    w=scene(); w.run(60)
    for n in ("Medusa","Gloire","Fly"): w.world_order(f'ship "{n}": order set plain sail'); w.world_order(f'ship "{n}": order steer east')
    while w.clock.tick<1860: w.run(60)
    for n in ("Medusa","Gloire","Fly"): w.world_order(f'ship "{n}": order steer west')
    w.run(120); print(tag,w.clock.tick,st(w),key(w,"Gloire")); p=D+tag+".json"; replay.save_to_file(w,p); ref=rest(w); print("  played on:",[x for x in ref[0] if x[0]>1700 and "ilot" not in x[1]])
    for q in (p,D+"trunk.json") if tag=="top" else (p,):
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            x,r=replay.load_report(q,ship_factory) if road=="checkpoint" else (replay.replay(replay.load_file(q),ship_factory,road=road),None); s0=st(x),key(x,"Gloire"); a=rest(x); print("  ",os.path.basename(q),road,s0,"| played on same as this tree's:",a==ref,"|",[y for y in a[0] if y[0]>1700 and "ilot" not in y[1]] if a!=ref else "","|",(r.words if r else "")); sys.stdout.flush()
if c=="behind":  # the boat is away when the ship goes behind the head
    w=begin("x1",(50.1475,-5.0235),(0,8),[("Juno","frigate","britain",(50.1375,-5.014),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",90)],orders=("let go the best bower",)); w.run(60); w.world_order('ship "Juno": order set plain sail'); w.world_order('ship "Juno": order steer east'); t=w.clock.tick; print(where(w),st(w)); say(w,"send the boat to the Juno with the boatswain")
    for k in range(14): w.run(300); print("   ..",w.clock.tick,where(w),st(w),"|",w.submit("the boat").text[:110])
    for h in w.hulls.values():
        for e in h.log:
            if e.tick>=t and e.kind.startswith(("boat","person","lookout.sail")) and "ilot" not in e.text: print("      ",e.tick,f"[{h.ship.name}]",e.text[:190])
if c=="captor":  # Juno, her own captain, inside the head; the struck Fly outside it
    from freesail.world import sight
    w=begin("x1",(50.149,-5.032),(0,8),[("Juno","frigate","britain",(50.146,-5.022),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",180),("Fly","merchant brig","france",(50.138,-4.998),"patrolling off the Lizard within 10 miles","cruise off the Lizard within 10 miles",90)],orders=("let go the best bower",))
    w.run(30); w.world_order('ship "Fly": order heave to'); w.world_order('ship "Juno": order heave to'); w.run(60); print([h.ship.name for h in w.hulls.values()]); V={v.name:v for v in F.sails(w)}; V["Fly"].struck=True; t=w.clock.tick
    J=next((h for h in w.hulls.values() if h.ship.name=="Juno"),None); Fy=next((h for h in w.hulls.values() if h.ship.name=="Fly"),None)
    from freesail.world.geo import bearing_and_distance as bd
    for k in range(20):
        a,b=V["Juno"].position,V["Fly"].position; q=bd(a,b)
        with w.as_hull(J): s_=w.submit("the strangers").text[:150].replace("\n"," "); ci=getattr(w.captain,"state",None) if getattr(w,"captain",None) else None
        print("  ",w.clock.tick,"truth %.0f deg %.2f nm"%(q[0],q[1]/1852),"| state",ci,"|",s_); w.run(450)
    for h in (J,Fy):
        if h is None: continue
        for e in h.log:
            if e.tick>=t and e.kind.startswith(("boat","prize","lookout.sail","captain","order","intent")) and "ilot" not in e.text: print("      ",e.tick,f"[{h.ship.name}]",e.kind,e.text[:170])
