"""by geometry: ports whose way to sea has no outer road short of its last mark, and what comes after the last channel mark; and how long 'stands on' would last on the line she came by"""
from freesail.api.session import make_world
import s35, yaml, math
from freesail.world import captains as C, ports as P
from freesail.world.geo import Position, bearing_and_distance as bd, destination
w=s35.world("falmouth",Position(50,-5),270,region="channel-west"); ch=w.chart; n=0; noroad=[]; foul=[]; never=[]; one=[]; land=[]
for pid,f in P.port_files().items():
    try: pt=P.load_port(f,ch)
    except Exception as e: print(pid,e); continue
    if not pt.tracks.get("to_sea"): continue
    n+=1; pt.track_notes={"to_sea":{"reached_nm":0.1}}; L=C.Planner(w)._port_track(pt,"to_sea"); k=[i for i,l in enumerate(L) if l.kind=="channel"]
    if not k: one.append((pid,[l.kind for l in L])); continue
    i=k[-1]; nxt=L[i+1] if i+1<len(L) else None
    a=L[i-1].position if i else pt.anchorage.position; m=L[i].position
    if nxt is None: continue
    fl=ch.line_passes(m,nxt.position,185.2); 
    if nxt.kind!="out": noroad.append(pid); 
    if fl and nxt.kind!="out": foul.append((pid,fl[0][0].name,round(bd(m,nxt.position)[1]/1852,1)))
    if nxt.kind=="out" and fl:
        head=math.degrees(0) or bd(a,m)[0]; s=0; hit=None
        while s<5*1852 and ch.line_passes(destination(m,head,s),nxt.position,185.2): 
            s+=50; 
            q=destination(m,head,s); dd=ch.depth_at(q) if hasattr(ch,"depth_at") else None
            if hit is None and isinstance(dd,(int,float)) and dd<3.4: hit=s
        never.append((pid,fl[0][0].name,"clear after nm",round(s/1852,2),"shoal at nm",hit and round(hit/1852,2)))
print("with a way to sea",n); print("a figure does nothing (no mark is a channel's):",one); print("next is no outer road:",len(noroad),noroad); print("  and its line is foul within a cable:",foul); print("stands on at the road's line:",never)
