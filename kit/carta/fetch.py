# the sources of mediterranean-west into the build's cache, by the build's own functions, with a plain agent name
import sys,urllib.request as u
from pathlib import Path
sys.path.insert(0,"/home/user/wt-h2/tools"); import build_charts as B
R=u.Request
def plain(url,*a,headers=None,**k):
    h=dict(headers or {}); h["User-Agent"]="python-urllib"
    return R(url,*a,headers=h,**k)
B.urllib.request.Request=plain
box=B.REGIONS["mediterranean-west"]["fetch"]; C=Path("/scratch/src-cache")
log=lambda s: print(str(s).replace("%5B","["),flush=True)
for v in ("elevation","elevation_max"):
    f=B.fetch_emodnet(v,box,C,False,log); print(f.path.name,f.bytes,f.sha256,flush=True)
f=B.fetch_gebco_extract(B.gebco_box(box) if hasattr(B,"gebco_box") else {"south":box["south"]-.1,"north":box["north"]+.1,"west":box["west"]-.1,"east":box["east"]+.1},C,False,log); print(f.path.name,f.bytes,f.sha256)
