import sys; sys.path[:0]=[".","tests","tools"]
import audit_chart as A
from types import SimpleNamespace as NS
c=A.load_chart(A.CHART_NAME); tide=A.T.load_tide()
from freesail.world.ports import load_port
from freesail.world.regimes import tide_span
SD=A.ships_draughts(); print("ships",SD)
why={"same spot":[], "no depth":[], "nothing floats":[], "tried":0}
for p in sorted(A.PORTS_DIR.glob("*.yaml")):
    port=load_port(p,c); lo,hi=tide_span(tide,port.anchorage.position)
    for i,o in (("mooring","anchorage"),("anchorage","outer_road")):
        a,b=getattr(port,i),getattr(port,o); k=port.id+":"+i
        if a.position==b.position: why["same spot"].append(k); continue
        h=c.depth_at(a.position)
        if h is None: why["no depth"].append(k); continue
        d=next((d for d in SD if d<=h+lo),0.)
        if a.deep_draught_ft is not None: d=a.deep_draught_ft*A.units.FOOT
        if d<=0: why["nothing floats"].append((k,round(h,1),round(lo,1),round(hi,1))); continue
        why["tried"]+=1
print({k:(v if isinstance(v,int) else (len(v),v[:60])) for k,v in why.items()})
au=A.Audit(); A.check_berths(au,c,tide); print(len(au.findings),au.info); [print(f.key,"|",f.text if hasattr(f,"text") else f) for f in au.findings]
