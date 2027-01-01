"""V63: her ship goes down in a very heavy sea and the player takes to the boat; then the ten minutes. from a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); from caught import *
from freesail.world.water import water_of
from freesail.api import queries
w=make("frigate-36",43.0); w.run(5); own=w.own; s=sea_of(w); print("sea",s.state,round(s.height_m,2)); w.run(3600); print("an hour on",round(sea_of(w).height_m,2))
say(w,"go to the launch"); say(w,"veer the boat astern"); say(w,"tow her with the boat to the NE")
st=water_of(own.ship); st.tons=1e5; w.run(5); print("foundered",own.ship.extra.get("foundered"),"lost",w.ship_lost)
for o in sys.argv[1:] or ["go to the launch"]: say(w,o)
b=w.own; print("in",b.ship.name)
for k in range(20):
    w.run(60)
    if w.own is not b: break
print("tick",w.clock.tick,"own",w.own.ship.name,"followed",w.__dict__.get("followed"),"captain",own.people.captain.name,own.people.captain.dead)
print(*sea(b.log),*[(e.tick,e.kind,e.text[:200]) for e in own.log if e.tick>3600][-8:],sep="\n   ")
for o in ("come alongside","go to the launch","go to the jolly boat","steer south"): say(w,o)
try: q=queries.snapshot(w); print("snapshot",len(str(q)),[x for x in q.get("boats",[])][:3])
except Exception as e: print("snapshot",type(e).__name__,e)
w.run(600); print("ran on",w.clock.tick)
