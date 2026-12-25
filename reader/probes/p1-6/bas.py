import sys,numpy as np,random; sys.path[:0]=[".","tests"]
import tests.test_coast_in_sight as C
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.geo import destination,bearing_and_distance
from freesail.world.regimes import tide_span
from freesail.world.tide import load_tide
ch=load_chart("channel-west"); names=("grand-chateau-aux-anglois","ile-verte-roscoff","pierre-blanche-bas","roche-piguet"); m={k:ch.features[k].position for k in names}
lo,hi=tide_span(load_tide(),m["roche-piguet"]); print("tide there %.2f to %.2f"%(lo,hi)); rng=random.Random(2)
for br in (268.,256.):
  for mi in(2.,1.,.3):
    own=destination(m[names[0]],br,mi*1852)
    print(f"-- castle on {br-180:.0f} at {mi} miles; ranges",{k[:12]:round(bearing_and_distance(own,p)[1]) for k,p in m.items()})
    for tide in (lo,4.5,6.7,hi):
        out={}
        for k in names:
            hs=[]
            for _ in range(16):
                s=V.coast_from(ch,own.lat_deg,own.lon_deg,tide,12000.,0,V.Ground(48.75,rng.uniform(0,400),rng.uniform(0,400)),25.)
                cell,kind,h=C._of_the_mark(s,own,m[k]); hs.append(h if kind else None)
            d=[h for h in hs if h is not None]; out[k[:14]]=f"{len(d)}/16 "+(f"{min(d):.1f}-{max(d):.1f}" if d else "")
        print(f"   tide {tide:5.2f}",out)
