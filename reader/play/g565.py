"""Scenes for 05b55c77b: neutrals, ours, struck, no colours; typed orders, and where the guns lie. g565.py SCENE. Plays, reads and prints."""
import os,sys,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import fight as F
from freesail.combat.guns import battery_of
HEAD=open("reader/play/ff.yaml").read().split("ships:\n")[0]
TAIL="\norders:\n  - beat to quarters\n  - cast loose the guns\n  - clear for action\n  - set plain sail\n"
def ship(n,what,nation,brg,cables,colours="shown",extra="",goal="patrolling off the Lizard within 10 miles"):
    la=49.5+cables/600*math.cos(math.radians(brg)); lo=-5.5+cables/600*math.sin(math.radians(brg))/math.cos(math.radians(49.5))
    return f'  - {{id: {n.lower().replace(" ","-")}, description: {what}, name: "{n}", nation: {nation}, position: {{lat_deg: {la:.5f}, lon_deg: {lo:.5f}}}, goal: "{goal}", intent: "cruise off the Lizard within 10 miles", colours: {colours}, heading_deg: 200{extra}}}\n'
def begin(name,*ships,tail=""):
    open(f"reader/play/g-{name}.yaml","w").write(HEAD+"ships:\n"+"".join(ships)+tail+TAIL); w=F.begin("g-"+name); w.run(60); print("==",name,"|",F.truth(w)); return w
def say(w,*ts):
    for t in ts:
        m=battery_of(w.ship).target; e=w.submit(t); n=battery_of(w.ship).target
        print("  >",w.clock.tick,t,"->",("REFUSED " if e.kind=="order.rejected" else "")+F.re.sub(r"^Order not carried out \(.*?\): ","",e.text)[:520],"| mark",F.name_of(w,n) if n else "-")
def tell(w,secs,words=("fire","fired","neutral","colours","at war","Dane","Danish","gun","friend")):
    t=w.clock.tick; w.run(secs)
    for e in w.players.log:
        if e.tick>=t and any(x in e.text for x in words) and "crew" not in e.text: print("     log",e.tick,e.kind,e.text[:260])
ENG="engage the frigate to starboard"
DAN=lambda d=5,b=240:ship("Freja","frigate","denmark",b,d); FR=lambda d=5,b=250,n="Gloire",c="shown":ship(n,"frigate","france",b,d,c,goal="cruising off the Lizard within 10 miles"); BR=lambda d=5,b=240:ship("Lively","frigate","britain",b,d)
CON=lambda d=4,b=240:ship("Medusa","frigate","britain",b,d,extra=", squadron: channel",goal="in company with the ship"); SQ="squadrons:\n  - {id: channel, name: the Channel squadron, kind: squadron, commander: the ship, members: [the ship, medusa], formation: line abreast, interval_cables: 4}\n"
if __name__=="__main__":
    c=sys.argv[1]
    if c=="neutral":
        for o in (ENG,"engage the ship to starboard","engage her to starboard","engage the {line} to starboard","lay her aboard: the frigate","lay her aboard","engage the enemy to starboard","give chase to the frigate"):
            w=begin("n1",DAN()); w.run(120); o=o.replace("the {line}",F.line(w,"Freja")); say(w,o)
        w=begin("n1",DAN()); w.run(120); say(w,ENG,"fire as they bear"); tell(w,600); say(w,"what is in sight","cease firing")
    if c=="neutral2":
        for d,f in ((4,6),(6,4),(3,9)):
            w=begin("n2",DAN(d,225),FR(f,255)); w.run(60); say(w,ENG,"engage the nearer frigate to starboard","engage the farther frigate to starboard","engage the ship to starboard","lay her aboard: the frigate","lay her aboard: the nearer frigate","lay her aboard","engage "+F.line(w,"Freja")+" to starboard","engage "+F.line(w,"Gloire")+" to starboard","engage the Danish frigate to starboard")
        print("the Dane first, alone; then an enemy comes"); w=begin("n3",DAN(4,225),FR(40,200)); w.run(60); say(w,ENG)
        for _ in range(40):
            w.run(60); 
            if F.w_dist(w,F.sails(w)[1])<1500: break
        print("  ",F.truth(w)); say(w,ENG,"engage the ship to starboard","lay her aboard: the frigate","engage her to starboard","lay her aboard","engage the enemy to starboard","lay the enemy aboard")
    if c=="ours":
        for n,mk,tl in (("o1",BR,""),("o2",CON,SQ)):
            w=begin(n,mk(),tail=tl); w.run(120); nm="Lively" if n=="o1" else "Medusa"
            say(w,ENG,"engage the ship to starboard","engage her to starboard","engage "+F.line(w,nm)+" to starboard","lay her aboard: the frigate","lay her aboard","engage the nearer frigate to starboard","give chase to the frigate",f"engage the {nm} to starboard",f"lay her aboard: the {nm}","engage the British frigate to starboard",f"lay her aboard: our consort the {nm}",f"engage our consort the {nm} to starboard")
            if n=="o2": say(w,"fire as they bear"); tell(w,300)
    if c=="struck":
        w=begin("s1",FR(5,240),FR(6,255,"Sibylle")); w.run(60); say(w,"engage the nearer frigate to starboard"); m=battery_of(w.ship).target; nm=F.name_of(w,m).split("(")[0]; print("  ",w.world_order(f'ship "{nm}": struck to the Amazon').text[:160]); w.run(5)
        say(w,ENG,"engage the ship to starboard","lay her aboard: the frigate","lay her aboard","engage her to starboard","engage "+F.line(w,nm)+" to starboard","give chase to the frigate")
        w=begin("s2",FR(5,240)); w.run(60); say(w,ENG); print("  ",w.world_order('ship "Gloire": struck to the Amazon').text[:160]); w.run(5); say(w,ENG,"lay her aboard: the frigate","lay her aboard","engage her to starboard")
        w=begin("s3",FR(5,240),BR(6,255)); w.run(60); say(w,"engage the French frigate to starboard"); print("  ",w.world_order('ship "Gloire": struck to the Amazon').text[:160]); w.run(5); say(w,ENG,"lay her aboard: the frigate","lay her aboard","engage her to starboard","engage the ship to starboard")
    if c=="nocol":
        for n,ss in (("c1",(FR(5,240,c="none"),)),("c2",(FR(5,240),ship("Lively","frigate","britain",255,6,"none"))),("c3",(FR(5,240,c="none"),BR(6,255))),("c4",(FR(5,240,c="none"),FR(6,255,"Sibylle")))):
            w=begin(n,*ss); w.run(60); say(w,ENG,"lay her aboard","lay her aboard: the frigate","engage the nearer frigate to starboard","engage her to starboard","engage the French frigate to starboard","lay her aboard: the French frigate","lay her aboard")

    if c=="hauled":
        for n,ss in (("c1",(FR(5,240),)),("c2",(FR(5,240),BR(6,255))),("c4",(FR(5,240),FR(6,255,"Sibylle")))):
            w=begin(n,*ss); w.run(30)
            for nm in (["Gloire"] if n!="c2" else ["Lively"]): print("  ",w.world_order(f'ship "{nm}": order haul down the colours').text[:200])
            w.run(90); print("  ",[i["words"][:130] for i in w.readings["strangers"]["items"]]); say(w,ENG,"lay her aboard","lay her aboard: the frigate","engage the nearer frigate to starboard","lay her aboard")
    if c=="hitstruck":
        from freesail.world import relations as R
        for n,ss in (("s1",(FR(5,240),FR(6,255,"Sibylle"))),("s2",(FR(5,240),)),("s3",(FR(5,240),BR(6,255)))):
            w=begin(n,*ss); w.run(60); say(w,"engage the nearer frigate to starboard","fire as they bear"); v=F.sails(w)[0]; v.struck=True; print("  (the",v.name,"has struck, nobody in her)"); say(w,ENG,"engage the ship to starboard","lay her aboard: the frigate","lay her aboard","engage her to starboard","engage "+F.line(w,v.name)+" to starboard","lay her aboard: "+F.line(w,v.name),"give chase to the frigate")
    if c=="three":
        g=lambda n,b,d:ship(n,"frigate","france",b,d,goal="cruising off the Lizard within 10 miles",extra="")
        w=begin("h3",g("Gloire",235,14),g("Sibylle",250,16),g("Renard",222,18),CON(4,200),tail=SQ)
