import json,glob,os,sys; sys.path[:0]=[os.getcwd()]
import tests.test_ports as T
from freesail.world.geo import bearing_and_distance as bd, Position
S="/scratch/day/"
w=T._track_world(); P={k:p.anchorage.position for k,p in w.dealings.ports.items()}
for f in sorted(glob.glob(S+"w1_*.json")):
    d=json.load(open(f)); tr={}
    for t,_,ships,*_ in d["places"]:
        for n,la,lo in ships: tr.setdefault(n,[]).append((t,la,lo))
    hits=[]
    for n,ps in tr.items():
        p=[(t,Position(la,lo)) for t,la,lo in ps]
        for i in range(1,len(p)-1):
            m=bd(p[i][1],p[i+1][1])[1]; was=max(bd(p[j][1],p[i][1])[1] for j in range(i))
            if m<250 and was>3700:
                k,dd=min(((k,bd(p[i][1],q)[1]) for k,q in P.items()),key=lambda x:x[1])
                if dd<9000: hits.append((n,p[i][0]//3600,k,round(dd)))
                break
    if hits: print(d["scen"],hits)
print(len(glob.glob(S+"w1_*.json")),"days read")
