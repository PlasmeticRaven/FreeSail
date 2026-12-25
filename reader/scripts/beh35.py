import s35
from freesail.world import captains as C, ports as P
from freesail.world.geo import Position
w=s35.world("falmouth",Position(50,-5),270,region="channel-west"); n=0
for pid,f in P.port_files().items():
    pt=P.load_port(f,w.chart)
    if not pt.tracks.get("to_sea"): continue
    pt.track_notes={"to_sea":{"reached_nm":0.1}}; L=C.Planner(w)._port_track(pt,"to_sea"); at=pt.anchorage.position; k=0; M=L[:]
    while len(M)>1 and M[0].kind=="channel" and C._behind(M[0],M[1],at): M.pop(0); k+=1
    n+=any(l.kind=="channel" for l in L)
    if k: print(pid,"from the berth drops",k,"of",len(L),[round(s35.nm(at,l.position),2) for l in L[:k+1]])
print("ports with a channel mark",n)
