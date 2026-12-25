import math,numpy as np
from datetime import datetime,timedelta
from freesail.core import sun as Sn
K=Sn.METRES_PER_DEGREE
def series(lat,lon,t0,mins,kn=0,crs=0,hidden=False):
    out=[]; la,lo=lat,lon
    for i in range(mins):
        t=t0+timedelta(minutes=i); x=lo*K*math.cos(math.radians(la))
        b,a=Sn.Sun(la).served_to_her(t,x,hidden=hidden); 
        if (b,a)!=Sn.SERVED_NIGHT: out.append((i,t,b,a))
        la+=kn/3600*math.cos(crs); lo+=kn/3600*math.sin(crs)/math.cos(math.radians(la))
    return out
def az(lat,lon,t):
    d,e=Sn.declination_and_equation_of_time(t); mi=t.hour*60+t.minute+t.second/60; h=np.radians((mi+e+4*lon)/4-180); L=np.radians(lat)
    return np.degrees(np.arcsin(np.sin(L)*np.sin(d)+np.cos(L)*np.cos(d)*np.cos(h))), np.degrees(np.arctan2(-np.sin(h)*np.cos(d),np.sin(d)*np.cos(L)-np.cos(d)*np.sin(L)*np.cos(h)))%360
def fit(o,know=None):
    x=np.array([45.,1.]); 
    def res(x):
        r=[]
        for i,t,b,a in o:
            k=know or (0,0); A,Z=az(x[0]+k[0]*i,x[1]+k[1]*i,t); r+=[(A-a)/.029,(((Z-b+180)%360)-180)/.29]
        return np.array(r)
    for _ in range(30):
        r=res(x); J=np.array([(res(x+np.eye(2)[k]*1e-4)-r)/1e-4 for k in range(2)]).T; x=x-np.linalg.lstsq(J,r,rcond=None)[0]
    return x
rng=np.random.default_rng(1)
def trial(name,t0,mins,lats,hidden=False,filt=None,moving=False):
    E=[]
    for _ in range(25):
        lat=rng.uniform(*lats); lon=rng.uniform(-3,3); kn=6 if moving else 0; c=rng.uniform(0,6.28)
        o=series(lat,lon,t0,mins,kn,c,hidden); o=[q for q in o if filt is None or filt(q[3])]
        if len(o)<5: continue
        # her run by log and compass is her own to know
        know=(kn/3600*math.cos(c),kn/3600*math.sin(c)/math.cos(math.radians(lat)))
        x=fit(o,know); E.append((abs(x[0]-lat)*60,abs(x[1]-lon)*60*math.cos(math.radians(lat)),len(o)))
    E=np.array(E); print(f"{name}: minutes used {E[:,2].mean():.0f}; latitude out by median {np.median(E[:,0]):.2f}, worst {E[:,0].max():.2f} nm; longitude median {np.median(E[:,1]):.2f}, worst {E[:,1].max():.2f} nm")
low=lambda a:-7<=a<0
J=datetime(1805,6,12,19,30); D=datetime(1805,12,12,15,30)
trial("June dusk, the sun 0 to 7 under, at rest",J,150,(49,50.5),filt=low)
trial("June dusk, at 6 knots",J,150,(49,50.5),filt=low,moving=True)
trial("December dusk",D,120,(49,50.5),filt=low)
trial("the first five minutes under alone",J,150,(49,50.5),filt=lambda a:-0.7<=a<0)
trial("hidden, noon hour",datetime(1805,6,12,11,30),60,(48.05,49.95),hidden=True)
for step in (1.0,2.0):
    Sn.SERVED_ALTITUDE_STEP_DEG,Sn.SERVED_BEARING_STEP_DEG=step,5.0
    trial(f"were it served to {step} deg and 5 deg of bearing under the horizon, June dusk",J,150,(49,50.5),filt=low)
Sn.SERVED_ALTITUDE_STEP_DEG,Sn.SERVED_BEARING_STEP_DEG=.1,1.0
print("-- hidden: a ship going N across 50 N at 8 knots, thick, from 49 57 N")
p=None
for i,t,b,a in series(49.95,-1.0,datetime(1805,6,12,11,30),40,8,0.0,True):
    if p and abs(a-p[1]-(p[1]-p[2]))>.3: print("  minute",i,"altitude",p[1],"->",a,"her true latitude then %.4f"%(49.95+8/3600*i))
    p=(b,a,p[1] if p else a)
print("-- hidden: starts on her start meridian and goes 10 cables W then E")
v=[Sn.Sun(49.5).served_to_her(datetime(1805,6,12,9,0),x,hidden=True) for x in(-50.,50.)]; print("  50 m west of the meridian she began on",v[0],"; 50 m east",v[1])
