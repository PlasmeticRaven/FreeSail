import math,numpy as np
from datetime import datetime,timedelta
from freesail.core import sun as Sn
K=Sn.METRES_PER_DEGREE
def true(lat,lon,t,ac,h): return Sn.Sun(lat).served_to_her(t,lon*K*math.cos(math.radians(lat)),ac,hidden=h)
print("an account 20 miles out, by its bearing from her true place (49.5 N, on her start meridian)")
def alt(lat,lon,t): return Sn.Sun(lat).elevation_deg(t,lon*K*math.cos(math.radians(lat)))
def setmin(day):
    t=datetime(1805,*day,14,0)
    while Sn.Sun(49.5).phase(t,0.)=="day": t+=timedelta(minutes=1)
    return t
rows={}
for nm,day in (("June",(6,12)),("December",(12,12))):
    t1=setmin(day); t0=t1-timedelta(minutes=1); noon=datetime(1805,*day,10,0)
    for br in range(0,360,45):
        la=49.5+20/60*math.cos(math.radians(br)); lo=20/60*math.sin(math.radians(br))/math.cos(math.radians(49.5)); ac=(la,lo)
        a,b=true(49.5,0,t0,ac,False),true(49.5,0,t1,ac,False); natural=alt(49.5,0,t1)-alt(49.5,0,t0)
        c,d=true(49.5,0,noon,ac,True),true(49.5,0,noon+timedelta(minutes=1),ac,False); nat2=alt(49.5,0,noon+timedelta(minutes=1))-alt(49.5,0,noon)
        print(f"  {nm} account {br:3d} deg off: sunset {a}->{b} (the sun itself {natural:+.2f}); clearing {c}->{d} (itself {nat2:+.2f})")
# what a payload reader works back: she knows the account. error's component along the sun's bearing from ONE daytime snapshot, and from the step
rng=np.random.default_rng(3); e1=[];e2=[];ov=[]
for _ in range(4000):
    br=rng.uniform(0,360); mi=20; dn=mi*math.cos(math.radians(br)); de=mi*math.sin(math.radians(br))
    la,lo=49.5+rng.uniform(-1,1),rng.uniform(-2,2); ac=(la+dn/60,lo+de/60/math.cos(math.radians(la)))
    t=datetime(1805,6,12,int(rng.integers(7,17)),int(rng.integers(0,59)))
    bz,az=true(la,lo,t,ac,False)            # the day's sun
    b2,a2=true(la,lo,t+timedelta(minutes=1),ac,True) # the step
    mine=alt(*ac,t); mine2=alt(*ac,t+timedelta(minutes=1))
    Z=math.radians(bz); truth=dn*math.cos(Z)+de*math.sin(Z)   # account ahead of her toward the sun: account's sun higher
    e1.append(abs((mine-az)*60-truth)); 
    e2.append(abs(((a2-az)-(mine2-mine))*60-truth))
print("error's part along the sun's bearing (true size up to 20 miles), miles wrong, median/worst: from ONE clear snapshot and the account %.1f/%.1f; from the step %.1f/%.1f"%(np.median(e1),max(e1),np.median(e2),max(e2)))
# lead's thought: hold the difference
def fit(o):
    x=np.array([49.,0.5]);
    f=lambda x:np.array([alt(x[0],x[1],t)-a for t,a in o])
    for _ in range(20):
        r=f(x);J=np.array([(f(x+np.eye(2)[k]*1e-4)-r)/1e-4 for k in(0,1)]).T;x=x-np.linalg.lstsq(J,r,rcond=None)[0]
    return x
R=lambda v:round(v/.1)*.1
for held in("unrounded","rounded"):
    err=[]
    for _ in range(300):
        br=rng.uniform(0,360);dn=20*math.cos(math.radians(br));de=20*math.sin(math.radians(br)); la,lo=49.5,0.; ac=(la+dn/60,lo+de/60/math.cos(math.radians(la)))
        t=datetime(1805,6,12,10,0); d=alt(la,lo,t)-alt(*ac,t); d2=R(alt(la,lo,t))-R(alt(*ac,t)) 
        h=d if held=="unrounded" else d2
        o=[R(alt(*ac,t+timedelta(minutes=m))+h)-alt(*ac,t+timedelta(minutes=m)) for m in range(60)]
        err.append(abs(np.mean(o)-d)*60)
    print("hold the difference,",held,": after an hour hidden the error's part along the sun's bearing is known to %.2f miles median, %.2f worst"%(np.median(err),max(err)))
