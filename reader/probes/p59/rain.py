"""V55: the sky the page is served, at the eye's own place, and the glass. From a tree's root."""
import sys; exec(open(sys.argv[0].rsplit("/",1)[0]+"/eye.py").read().split("still=make()")[0])
from freesail.api.readings import NO_SHIP_FOLLOWED_WORDS
w=make(); w.run(600)
for p in (None,"49 50 N 8 30 W","49 50 N 12 30 W","49 42 N 5 12 W"):
    if p: w.look_at(p)
    w.run(120); s=w.snapshot() if hasattr(w,"snapshot") else {}
    a=w.weather_plane(w.position); d,k=w.systems.surface_wind_at(a[0]/1000,a[1]/1000)
    c=w.systems.conditions_at(a[0]/1000,a[1]/1000,w.clock.ship_time)
    print(p,"shown",w.conditions.sky,w.conditions.weather,w.conditions.visibility,f"{w.wind.direction_from*57.3:.0f} {w.wind.speed*1.944:.1f}kn","| of the place",c.sky,c.weather,c.visibility,f"{d*57.3:.0f} {k*1.944:.1f}kn",flush=True)
