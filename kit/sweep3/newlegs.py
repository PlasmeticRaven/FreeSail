"""newlegs.py PORT... : each track with the anchorage's mark moved to its new place, each leg's least depth old | new (the engine's least_depth_along) and what the chart's dangers are near the end; and the marks near the new place."""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open("/KIT/sweep3/berth.py").read().split("if __name__")[0]); sys.path.insert(0,"/KIT/sweep3")
from places import P as NEW
import re,yaml,glob; from freesail.world.geo import Position
from freesail.world.ports import port_files
def pt(w,fid,at):
    if w==fid: return at
    if w in c.features: return c.features[w].position
    a,b,n,e,f,h=re.match(r"(\d+) ([\d.]+) ([NS]) (\d+) ([\d.]+) ([EW])$",w).groups(); return Position((int(a)+float(b)/60)*(1 if n=="N" else -1),(int(e)+float(f)/60)*(1 if h=="E" else -1))
for port in (A or NEW):
    d=yaml.safe_load(open(f"data/ports/{port}.yaml",encoding="utf-8")); fid=d["anchorage"]["feature"]; old=Position(d["anchorage"]["lat_deg"],d["anchorage"]["lon_deg"]); la,lo,_=NEW[port]; new=Position(la,lo)
    b,m=bd(old,new); print(f"== {port} {fid}: {m:.0f} m {P(b)} ({b:.0f}); {c.depth_at(old)/FM:.1f} -> {c.depth_at(new)/FM:.1f} fm")
    for k,L in (d.get("tracks") or {}).items():
        L=[x for x in L if isinstance(x,str)]
        if k=="to_sea" and L[0]!=fid: L=[fid]+L
        r=[]
        for x,y in zip(L,L[1:]):
            if fid not in (x,y): continue
            r.append(f"{x if y==fid else y}: {c.least_depth_along(pt(x,fid,old),pt(y,fid,old))[0]:.2f} | {c.least_depth_along(pt(x,fid,new),pt(y,fid,new))[0]:.2f}")
        print("  ",k,len(L),r)
    print("   near:", "; ".join(f"{f.id} ({f.kind}) {x:.0f} m {bb:.0f}" for x,bb,f in about(new,3500,None,9)))
