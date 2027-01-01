import sys; sys.argv=["x"]; sys.path.insert(0,"reader/play"); import fight as F
from freesail.combat.guns import battery_of
for sc in ("fa","fd","ff","fc"):
    w=F.begin(sc); w.run(360); print("==",sc,"|",F.truth(w))
    foe=next(v for v in F.sails(w) if v.name in F.FOES)
    for t in ("engage her to starboard","engage the {%s}"%foe.name,"engage her to starboard","engage the enemy to starboard","engage to starboard","engage the enemy frigate to starboard","lay her aboard","lay the enemy aboard"):
        t2=t
        if "{" in t: t2="engage "+(F.line(w,foe.name) or "?")
        e=w.submit(t2); print("   ",t2,"|",F.result(w,e),"| mark",F.marks(w),"|",F.re.sub(r"^Order not carried out \(.*?\): ","",e.text)[:300])
