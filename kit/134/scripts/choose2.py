import sys,os; sys.path.insert(0,"/scratch"); sys.path.insert(0,os.getcwd())
import hl; from hl import *; from choose import near
R=[("biscay-north",(47.3790,-2.6618),(47.3737,-4.7261)),("channel-east",(49.92,.1),(50.79,-1.23)),("channel-east",(49.64,-.31),(50.73,-.88)),("biscay-north",(47.39,-3.4),(47.72,-3.89)),("biscay-north",(47.7,-4.55),(47.68,-3.69)),("biscay-north",(47.72,-4.6),(47.46,-3.15)),("biscay-north",(46.68,-3.16),(47.74,-3.89)),("strait",(36.11,-4.68),(35.99,-5.56)),("biscay-north",(46.47,-4.55),(47.47,-3.2)),("channel-east",(49.65,-2.5),(50.45,-.8))]
last=None
for reg,s,e in R:
    if reg!=last: init(reg); last=reg
    w=W["w"]; pl=C.Planner(w); s,e=Position(*s),Position(*e); got=[]
    N=C.Planner._fewest_that_serve
    C.Planner._fewest_that_serve=lambda self,a,m,b,*x:(got.append(list(m)),N(self,a,m,b,*x))[1]; r=pl._round_headland(s,e); C.Planner._fewest_that_serve=N
    m=got[0] if got else r
    print(reg,s.lat_deg,s.lon_deg,"cyc",bool(got),"chosen",[q[0] for q in r])
    for k in [*range(1,len(m)+1),0]: 
        L=[s,*(q[1] for q in m[:k]),e]; print("    ",k,"serves",all(pl._crosses_nothing(a,b) for a,b in zip(L,L[1:])),"off land",near(w.chart,s,m[:k],e),"miles",round(sum(bearing_and_distance(a,b)[1] for a,b in zip(L,L[1:]))/NM,1),[q[0] for q in m[:k]][-1:])
