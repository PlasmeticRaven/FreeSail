# the least water by the chart along the way in, leg by leg, at the datum; and how wide the 3 m water is
import sys,os,yaml; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import Position as Q,bearing_and_distance as BD,destination as D
import re
c=load_chart('atlantic-east'); k=sys.argv[1]; t=yaml.safe_load(open(f'data/ports/{k}.yaml'))['tracks'][sys.argv[2]]
def pos(s):
    m=re.match(r'(\d+) ([\d.]+) N (\d+) ([\d.]+) ([EW])',s)
    if m: return Q(int(m[1])+float(m[2])/60,(int(m[3])+float(m[4])/60)*(1 if m[5]=='E' else -1))
    return c.feature(s).position
P=[pos(s) for s in t]
for a,b,s in zip(P,P[1:],t[1:]):
    br,d=BD(a,b); xs=[(c.depth_at(D(a,br,x)) or 0) for x in range(0,int(d)+1,5)]
    def w(x):
        q=D(a,br,x); o=[]
        for sd in(-90,90):
            r=0
            while r<1500 and (c.depth_at(D(q,br+sd,r)) or 0)>=2.0: r+=10
            o.append(r)
        return o
    print(f'  to {s}: bearing {br:.0f} {d:.0f} m, least {min(xs):.1f} m, 2 m water each side at its narrowest {min((w(x) for x in range(0,int(d)+1,50)),key=sum)}')
