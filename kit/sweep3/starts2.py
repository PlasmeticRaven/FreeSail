"""starts2.py : for each of the 31 the place a captain bound in begins (the way in's own first mark where the file has one three to twelve miles off, else four miles off on the clearest line from both marks), and runs: a brig and a frigate, the wind astern of her course and on either beam."""
import sys; sys.argv=["x"]; exec(open("/KIT/sweep3/berth.py").read().split("if __name__")[0]); sys.path.insert(0,"/KIT/sweep3")
from places import P as NEW
import yaml,re,subprocess; from freesail.world.geo import Position
def pt(w):
    if w in c.features: return c.features[w].position
    a,b,n,e,f,h=re.match(r"(\d+) ([\d.]+) ([NS]) (\d+) ([\d.]+) ([EW])$",w).groups(); return Position((int(a)+float(b)/60)*(1 if n=="N" else -1),(int(e)+float(f)/60)*(1 if h=="E" else -1))
L=list(NEW)
for k in L:
    d=yaml.safe_load(subprocess.run(["git","-C","/home/user/wt-352","show",f"HEAD:data/ports/{k}.yaml"],capture_output=True,text=True).stdout); a=d["anchorage"]; o=Position(a["lat_deg"],a["lon_deg"]); n=Position(*NEW[k][:2]); s=None
    for w in (d.get("tracks") or {}).get("from_sea",[]):
        q=pt(w)
        if 3*1852<=bd(q,n)[1]<=12*1852: s=q
    how="its way in"
    if s is None:
        how="chosen"; best=(-9,)
        for b in range(0,360,5):
            x=dp(n,b,4*1852)
            def least(z):
                bb,m=bd(x,z); return min((c.depth_at(dp(x,bb,m*i/60)) or -9) for i in range(0,60))
            v=min(least(n),least(o),12)
            if v>best[0]: best=(v,b,x)
        s=best[2]
    b,m=bd(n,s); print("#",k,how,f"{m/1852:.1f} nm {P(b)}",file=sys.stderr); b=round(b)
    near=[x for x in L if x!=k][0]
    for ship in ("merchant-brig","frigate-36"):
        for w in (b,(b+90)%360,(b-90)%360): print("in",k,near,ship,w,10,14,f"{s.lat_deg:.4f},{s.lon_deg:.4f}")
