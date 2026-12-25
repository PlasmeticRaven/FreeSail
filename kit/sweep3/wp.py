"""wp.py A B lat lon half step(min) : the best one waypoint between A and B (features or 'lat lon'), by least depth, in hundredths of a minute."""
import sys; X=sys.argv[1:]; exec(open("/KIT/sweep3/way.py").read().split("ps=[pt")[0].replace("X=sys.argv[1:]; ","",1))
A,B=pt(X[0]),pt(X[1]); la,lo,h,st=map(float,X[2:6]); out=[]
import itertools
n=int(h/st)
def least(p,q): return c.least_depth_along(p,q)[0]
for i,j in itertools.product(range(-n,n+1),repeat=2):
    a,o=round(la*60+i*st,2),round(lo*60+j*st,2); q=Position(a/60,o/60); d=min(least(A,q),least(q,B)); out.append((d,bd(A,q)[1]+bd(q,B)[1],f"{int(abs(a)//60)} {abs(a)%60:05.2f} {'N' if a>0 else 'S'} {int(abs(o)//60)} {abs(o)%60:05.2f} {'E' if o>0 else 'W'}"))
out.sort(key=lambda x:(-round(x[0],1),x[1]))
for d,m,w in out[:6]: print(f"{d:.2f} m, {m:.0f} m long, {w}")
