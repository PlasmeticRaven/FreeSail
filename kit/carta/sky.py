import sys,os,math,json; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import Position as P
c=load_chart("atlantic-east"); out={}
V={"the outer road":(37.58,-.984),"a mile off":(37.565,-.985),"three miles off":(37.53,-.985),"the Bay":(37.59115,-.9791)}
for n,(a,b) in V.items():
    o=P(a,b); sky=[]
    for az in range(0,360,2):
        best=(-9,0,0)
        for d in list(range(60,3000,30))+list(range(3000,9000,90)):
            q=o.advanced(d*math.sin(math.radians(az)),d*math.cos(math.radians(az))); h=c.land_height_at(q)
            if h is None: continue
            t=math.degrees(math.atan2(h-3-d*d/2/6371000/1.17,d))
            if t>best[0]: best=(t,d,h)
        sky.append([az,round(best[0],2),best[1],round(best[2],1)])
    out[n]=sky
S={}
for i,f in c.features.items():
    if 37.54<f.position.lat_deg<37.62 and -1.06<f.position.lon_deg<-.92: S[i]=(c.land_height_at(f.position),c.depth_at(f.position))
json.dump({"sky":out,"marks":S},open(sys.argv[2],"w"))
