import math,sys,os; R="/home/user/wt-dart"; sys.path[:0]=[R]; os.chdir(R)
from pathlib import Path
from freesail.world.chart import Chart,load_manifest
from freesail.world.geo import Position as P, bearing_and_distance as bd, destination as dest
def osgb(E,N):
    a,b=6377563.396,6356256.909; F0=.9996012717; la0,lo0=math.radians(49),math.radians(-2); N0,E0=-100000,400000; e2=1-b*b/a/a; n=(a-b)/(a+b)
    def M(p): return b*F0*((1+n+1.25*n**2+1.25*n**3)*(p-la0)-(3*n+3*n*n+21/8*n**3)*math.sin(p-la0)*math.cos(p+la0)+(15/8*n*n+15/8*n**3)*math.sin(2*(p-la0))*math.cos(2*(p+la0))-35/24*n**3*math.sin(3*(p-la0))*math.cos(3*(p+la0)))
    p=la0; m=0
    while abs(N-N0-m)>1e-5: p=(N-N0-m)/(a*F0)+p; m=M(p)
    s,c,t=math.sin(p),math.cos(p),math.tan(p); nu=a*F0/math.sqrt(1-e2*s*s); rho=a*F0*(1-e2)/(1-e2*s*s)**1.5; et=nu/rho-1; d=E-E0
    la=p-t/(2*rho*nu)*d**2+t/(24*rho*nu**3)*(5+3*t*t+et-9*t*t*et)*d**4
    lo=lo0+d/(c*nu)-d**3/(6*c*nu**3)*(nu/rho+2*t*t)+d**5/(120*c*nu**5)*(5+28*t*t+24*t**4)
    # to WGS84
    H=0; nu=a/math.sqrt(1-e2*math.sin(la)**2); x,y,z=(nu+H)*math.cos(la)*math.cos(lo),(nu+H)*math.cos(la)*math.sin(lo),((1-e2)*nu+H)*math.sin(la)
    tx,ty,tz,k=446.448,-125.157,542.060,-20.4894e-6; rx,ry,rz=(math.radians(v/3600) for v in(.1502,.2470,.8421))
    X=tx+(1+k)*x-rz*y+ry*z; Y=ty+rz*x+(1+k)*y-rx*z; Z=tz-ry*x+rx*y+(1+k)*z
    A,B=6378137.,6356752.3142; E2=1-B*B/A/A; q=math.hypot(X,Y); la=math.atan2(Z,q*(1-E2))
    for _ in range(6): nu=A/math.sqrt(1-E2*math.sin(la)**2); la=math.atan2(Z+E2*nu*math.sin(la),q)
    return P(math.degrees(la),math.degrees(math.atan2(Y,X)))
K=osgb(180724,40560); W=osgb(182700,34900)
print("Killiganoon %.5f %.5f; Penarrow %.5f %.5f"%(K.lat_deg,K.lon_deg,W.lat_deg,W.lon_deg)); print("check: Mylor harbour's mouth SW 821 354",osgb(182100,35400).lat_deg,osgb(182100,35400).lon_deg,"(50.17882 -5.05369 by the page)")
br,_=bd(W,K); print("the line, true %.1f (from the ship to the house)"%br, "; by compass at 25 W %.1f, at 22 W %.1f"%((br+25)%360,(br+22)%360))
c=Chart("channel-west",load_manifest(Path(R+"/data/charts")),Path(R+"/data/charts")); br0=bd(K,W)[0]
dang=[f for f in c.features.values() if f.id in("black-rock-falmouth","lugo-rock","governor-rock","st-mawes-bank","st-anthony-head")]
for km in(2.4,2.6,2.8,3.0,3.1,3.2,3.4,3.6,3.8,4.0,4.4,4.8):
    p=dest(W,br0,km*1000); print(f"  {p.lat_deg:.4f} {-p.lon_deg:.4f} = 50 {60*(p.lat_deg-50):.1f} N 5 {60*(-p.lon_deg-5):.1f} W depth {c.depth_at(p):.1f} | "+", ".join(f"{f.id[:12]} {bd(p,f.position)[1]/185.2:.1f}c" for f in dang)+f" | shore {c.nearest_shore(p).distance_m/185.2:.1f}c")
for t in("5 01.4","5 01.5","5 01.6","5 01.7","5 01.8"):
    p=P(50+8.9/60,-(5+float(t.split()[1])/60)); print("50 08.9 N",t,"W depth",round(c.depth_at(p),1))
print("---- legs")
def leg(p,q):
    b,d=bd(p,q); n=int(d/10); L=[dest(p,b,d*i/n) for i in range(n+1)]
    dep=[c.depth_at(x) for x in L]; k=min(range(len(L)),key=lambda i:dep[i])
    near=min(((min(bd(x,f.position)[1] for x in L),f.name) for f in dang)); allr={f.id[:12]:round(min(bd(x,f.position)[1] for x in L)/185.2,1) for f in dang}
    return f"least {dep[k]:.1f} m at {L[k].lat_deg:.4f} {-L[k].lon_deg:.4f}; cables off {allr}"
road,out=c.features["carrick-road"].position,c.features["falmouth-outer-road"].position
brig=P(50.1651,-5.0314)
print("straight, Road to outer road:",leg(road,out))
for n,p in(("proposed 50 08.9 N 5 01.5 W",P(50+8.9/60,-5-1.5/60)),("50 08.9 N 5 01.6 W",P(50+8.9/60,-5-1.6/60)),("50 08.9 N 5 01.7 W",P(50+8.9/60,-5-1.7/60)),("50 08.5 N 5 01.5 W",P(50+8.5/60,-5-1.5/60))):
    print(n,"\n   from the Road:",leg(road,p),"\n   from the smack's brig's start:",leg(brig,p),"\n   to the outer road:",leg(p,out))
print("---- starts")
for n,s in (("dispatches' start",P(50.1665,-5.0351)),("smack's start",P(50.1640,-5.0338)),("Carrick Road",road)):
    for m,p in (("08.9/01.5",P(50+8.9/60,-5-1.5/60)),("08.5/01.5",P(50+8.5/60,-5-1.5/60))): print(n,m,leg(s,p))
p=P(50+8.5/60,-5-1.5/60); print("08.5/01.5 depth",c.depth_at(p),"shore",c.nearest_shore(p),[(f.id,round(bd(p,f.position)[0]),round(bd(p,f.position)[1]/185.2,1)) for f in dang])
