from meas import *
import copy
w=world(); w.run(60); c=w.chart
for face,gl in (("270","none"),("300","none"),("285","low")):
    pic,req=ask(w,face,deck=True,glass=gl); g=draw(req); r=copy.deepcopy(req); r["coast"]=None; g0=draw(r); save(g,"coast_%s_%s"%(face,gl))
    D=np.abs(g["img"][30:]-g0["img"][30:]).max(2)>4; f=345/math.tan(math.radians(22.5))*[1,8,20][req["aim"]["glass"]]; e=stand(req["ship"])["at"]; turn=float(face); print(face,gl,"eye",[round(x,2) for x in e])
    for x in range(40,1280,130):
        ys=np.nonzero(D[:,x])[0]; rel=turn+math.degrees(math.atan((x+.5-640)/f)); best=(-9,0,0)
        for d in range(200,60000,60 if d<9000 else 150) if False else list(range(200,12000,40))+list(range(12000,70000,150)):
            z=c.elevation_at(destination(w.position,(90+rel)%360,d))
            if z is None or z<=0: continue
            a=(z-d*d/(2*6371000*7/6)-e[2])/d
            if a>best[0]: best=(a,d,z)
        ca=math.cos(math.atan((x+.5-640)/f)); y=375-f*best[0]/ca if best[1] else None
        print("  column %4d bearing %.1f"%(x,(90+rel)%360),"chart: top of land y %s (%.0f m high, %.1f nm)"%(None if y is None or best[0]<-.0016 else round(y),best[2],best[1]/1852),"| drawn y %s..%s"%((ys.min()+30,ys.max()+30) if len(ys) else ("none","")),flush=True)
