"""V57: an observer follows a ship 1,100 km off for a minute and lets go: the Channel ship's wind after. From a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); src=open(__file__.rsplit("/",1)[0]+"/eye.py").read().split("still=make()")[0]
a=src.index("  - {id: a"); b=src.index("''')",a)
exec(src[:a]+'''  - {id: a, description: cutter, name: Aa, nation: britain, position: 49 20 N 5 50 W, goal: "patrolling off the Wolf within 4 miles"}
  - {id: b, description: merchant brig, name: Bb, nation: britain, position: 45 00 N 19 00 W, goal: "bound for Falmouth", intent: "bound for Falmouth"}
'''+src[b:])
def wind(w):
    v=w.vessels.find("Aa"); h=getattr(w,"weather_plane",None); p=h(v.position) if h else [1000*q for q in (w.ship_x_km,w.ship_y_km)]; d,k=w.systems.surface_wind_at(p[0]/1000,p[1]/1000); return f"{d*57.3:.0f} {k*1.944:.0f}kn"
for how in ("nobody","Bb"):
    w=make(); w.run(600)
    if how!="nobody": w.follow("Bb"); w.run(120); w.follow("nobody")
    o=[]
    for n in (60,3600,6*3600): w.run(n); o.append((wind(w),len(w.systems.systems)))
    print(how,o,flush=True)
