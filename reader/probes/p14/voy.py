# traders with a cargo for St Malo, made as the business makes them; sailed far, for days
import sys,os,time; sys.path[:0]=[".","tests"]
exec(open("/tmp/probes/p10/seeds.py").read().split("put=B.Business._put")[0])
from freesail.world.geo import Position, bearing_and_distance as bd
w=make_world(int(sys.argv[1]),"data/ships/topsail-schooner.yaml",Scenario(ports=ids,**(sc0|dict(position={"lat_deg":50.3,"lon_deg":-2.0},wind_from_deg=float(sys.argv[3]))))); b=w.business; P=w.ports.ports
B.Business._follow=lambda self: None
names=iter("Alpha Bravo Charlie Delta Echo Foxtrot Golf Hotel".split()); V=[]
for a in ("weymouth","poole","alderney"):
    v=b._put("trade","merchant brig","denmark",next(names),P[a].anchorage.position,"trade 60 tons of salt from %s to St Malo"%P[a].name,"x","at anchor",departing=a)
    if v is not None: V.append(v)
    else: print(a,"refused")
for q in ((49.6,-2.9),(49.3,-2.9)):
    v=b._put("trade","merchant brig","denmark",next(names),Position(*q),"bound for St Malo","x","edge"); 
    if v is not None: V.append(v)
    else: print(q,"refused")
print("made",[(v.name,b.drawn[-1].intent if 0 else "") for v in V]); road,bay=P["st-malo"].anchorage.position,P["st-malo"].outer_road.position; last={}; t=time.time()
for h in range(int(sys.argv[2])*4):
    w.run(900)
    for v in V:
        br=v.brain; pl=v.plan[0] if v.plan else None; k=(v.done,str(pl)[:80],str(getattr(br,"state",""))[:30],str(getattr(br.intent,"words",br.intent))[:90] if br and br.intent else None,getattr(v,"detail",""))
        if last.get(v.id)!=k: last[v.id]=k; print("%.1fh"%(w.clock.tick/3600),v.name,"road %.1f bay %.1f"%(bd(v.position,road)[1]/1852,bd(v.position,bay)[1]/1852),k,flush=True)
print("LAST",[(v.name,v.done,(v.story or ())[-2:] if hasattr(v,"story") else "") for v in V]); print([(d.name,d.ended,getattr(d,"landed","")) for d in b.drawn if d.name in [v.name for v in V]],"%.0f s"%(time.time()-t))
