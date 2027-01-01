"""V66: an observer's sun and weather as the eye moves, and a ship followed there. from a tree's root."""
import sys; H=__file__.rsplit("/",1)[0]; exec(open(H.replace("p67","p59")+"/follow.py").read().split("for how in")[0].replace("__file__",repr(H.replace("p67","p59")+"/follow.py")))
w=make(); w.run(600); w.world_order('ship "Bb": intent bound for Falmouth')
def s(t): x=w.sun_times(); print(f"  {t:22s} sunrise {x.sunrise:%H:%M:%S} {w.daylight() if callable(w.daylight) else w.daylight:8s} {w.conditions.sky}, {w.conditions.weather}",flush=True)
s("where it began")
for o in ("38 40 N 9 30 W","44 30 N 30 00 W","49 42 N 5 12 W"): w.look_at(o); w.run(120); s("look "+o)
w.follow("Bb"); w.run(120); s("following Bb, 19 W"); w.follow("nobody"); w.run(120); s("nobody")
