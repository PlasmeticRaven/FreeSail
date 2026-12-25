# three traders with cargoes for St Malo from her three open ports, off her coast; landed, laden for home; is she ever on the land
import sys,time; sys.path[:0]=[".","tests"]
exec(open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0])
from freesail.world.geo import Position, bearing_and_distance as bd
from freesail.world.ships import land_crossing
B.Business._follow=lambda s:None
w=make_world(3,"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**(sc0|dict(position={"lat_deg":50.3,"lon_deg":-2.0})))); b=w.business; P=w.ports.ports; V={}
for v in list(w.vessels.vessels): v.done=True
for i,a in enumerate(("alderney","weymouth","poole")):
    v=b._put("trade","merchant brig","denmark","T"+a,Position(48.78,-2.25-.01*i),"trade 60 tons of salt from %s to St Malo"%P[a].name,"x","s"); V[a]=v; v.brain._business["drawn_in_port_s"]=11.5*3600.
seen={a:[None,0,0.0,[]] for a in V}; t=time.time()
for i in range(int(float(sys.argv[1])*12)):
    w.run(300)
    for a,v in V.items():
        s=seen[a]; it=str(getattr(v.brain.intent,"words","")); d=w.chart.depth_at(v.position)
        if it!=s[0]:
            s[0]=it; print("%.1fh"%(w.clock.tick/3600),a,it,"| plan:",land_crossing(w,v.position,v.plan),"| warning",getattr(v,"warning",""),flush=True)
        if d is not None and d<=0 and not v.done:
            s[1]+=1; s[3].append("%.3f %.3f %.0f m"%(v.position.lat_deg,v.position.lon_deg,-d))
        if v.done and s[2]!=1: s[2]=1; print("%.1fh"%(w.clock.tick/3600),a,"done at",v.position,flush=True)
        if i%24==0: print("   %.1fh"%(w.clock.tick/3600),a,v.position,"on land so far",s[1],s[3][-1:],flush=True)
print("END",{a:(s[1],s[3][:3],s[3][-2:]) for a,s in seen.items()},"%.0f s"%(time.time()-t))
