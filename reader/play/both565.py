"""An enemy under British colours beside a true British frigate: can he ever name her to the guns? both565.py TICK. Plays, reads and prints."""
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import g565 as G, fight as F
from g565 import say
from freesail.combat.guns import battery_of
for at in (360,420):
    for words in ("line","nearer","farther","British","nearer British","farther British","Gloire","the one","ours"):
        w=F.begin("ff"); w.run(at); g=next(v for v in F.sails(w) if v.name=="Gloire"); it=F.item(w,g)
        if words=="line": print("==",at,F.truth(w)); [print("     ",i["id"],i["words"][:230]) for i in w.readings["strangers"]["items"]]
        t={"line":"engage "+F.line(w,"Gloire")+" to starboard","Gloire":"engage the Gloire to starboard","the one":"engage "+F.line(w,"Gloire").split(", bearing")[0]+", bearing "+str(it["bearing"])+" to starboard","ours":"engage the enemy to starboard"}.get(words,f"engage the {words} frigate to starboard")
        say(w,t)
        if battery_of(w.ship).target: say(w,"lay her aboard","lay the enemy aboard","stand by to board","lay her aboard: the frigate")
print("\n#### our own consort near, the stranger under British colours; and the round a captain goes, in the game's own words")
for sc,ss,tl in (("k1",(ship:=G.ship("Gloire","frigate","france",250,6,"British",goal="cruising off the Lizard within 10 miles"),G.CON(4,235)),G.SQ),("k2",(ship,G.BR(9,290)),"")):
    w=G.begin(sc,*ss,tail=tl); w.run(60); print("  ",F.truth(w))
    for v in ("engage {} to starboard","lay her aboard: {}"):
        for x in ("the frigate",F.line(w,"Gloire"),"the nearer frigate","the farther frigate","the British frigate","the nearer British frigate","the farther British frigate"): say(w,v.format(x)) if not battery_of(w.ship).target else None
