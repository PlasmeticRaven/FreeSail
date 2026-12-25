"""Her true place from the served sun alone: minutes of (bearing, altitude) and the served clock, fitted."""
import pathlib,math,sys,re
import numpy as np
from datetime import datetime
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.api import queries
from freesail.core import sun as Sn
name,start,mins=sys.argv[1],sys.argv[2],int(sys.argv[3])
p=pathlib.Path(sys.argv[0]).parent/f"sf-{name}-{start.replace(':','')}.yaml"; p.write_text(re.sub(r"(?m)^start:.*$",f"start: {start}",pathlib.Path(f"data/scenarios/{name}.yaml").read_text(),count=1))
sf=load_scenario(p); w=make_scenario_world(sf); begin(w,sf)
obs=[];p0=w.position
for m in range(mins):
    s=queries.snapshot(w); 
    if m==0: print("clock served:",{k:s[k] for k in s if k in("ship_time","clock","daylight")}, "reckoning" , (s.get("reckoning") or {}).get("position"))
    obs.append((w.clock.ship_time,s["sun"]["bearing_deg"],s["sun"]["altitude_deg"])); w.run(60)
def alt(lat,lon,t):
    d,e=Sn.declination_and_equation_of_time(t); mi=t.hour*60+t.minute+t.second/60; h=np.radians((mi+e+4*lon)/4-180); la=np.radians(lat)
    a=np.degrees(np.arcsin(np.sin(la)*np.sin(d)+np.cos(la)*np.cos(d)*np.cos(h))); z=np.degrees(np.arctan2(-np.sin(h)*np.cos(d),np.sin(d)*np.cos(la)-np.cos(d)*np.sin(la)*np.cos(h)))%360
    return a,z
q=[(Sn.served_moment(t),b,a) for t,b,a in obs]
def res(x):
    # place at start and a steady drift
    r=[]
    for i,(t,b,a) in enumerate(q):
        A,Z=alt(x[0]+x[2]*i/60,x[1]+x[3]*i/60,t); r+= [(A-a)/0.029, (((Z-b+180)%360)-180)/0.29]
    return np.array(r)
x=np.array([45.0,0.0,0,0])
for _ in range(25):
    r=res(x); J=np.array([(res(x+np.eye(4)[k]*1e-4)-r)/1e-4 for k in range(4)]).T; x=x-np.linalg.lstsq(J,r,rcond=None)[0]
pe=w.position; mid=len(q)-1
own=getattr(w,"origin",None)
print("fit",x[:2],"true",p0.lat_deg,p0.lon_deg,"| longitude counted from the start meridian (origin",own and own.lon_deg,")")
dl=(x[0]-p0.lat_deg)*60; print(name,start,"visibility",getattr(__import__("freesail.api.readings",fromlist=["x"])._conditions_of(w),"visibility_nm",None),"daylight",w.daylight,": latitude out by %.2f nm after %d min"%(dl,mins),"longitude out by %.2f nm"%((x[1]-(p0.lon_deg))*60*math.cos(math.radians(p0.lat_deg))), "or, from the origin's meridian, %.2f"%((x[1]-(p0.lon_deg-own.lon_deg))*60*math.cos(math.radians(p0.lat_deg)) if own else 0))
