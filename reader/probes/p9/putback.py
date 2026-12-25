import sys; sys.path[:0]=[".","tests","tools"]
import numpy as np, importlib, os
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart, load_manifest
import tests.test_coast_in_sight as T, tests.test_chart_waters as W
cw=load_chart("channel-west"); la=V._layer(cw,"2"); lv=V._level_of(cw,la.step_sec); n=V.BLOCK
spec=load_manifest()["regions"]["channel-west"]["tiles"]["3"]
def run(f,*a):
    try: f(*a); return "passes"
    except AssertionError as e: return "CAUGHT "+str(e)[:60].replace("\n"," ")
rng=np.random.default_rng(1)
for h in ("falmouth-helford","plymouth-cawsand","scilly","brest-iroise","roscoff"):
    cells=[]
    for t in spec:
        if t["harbour"]!=h: continue
        r0,c0=int(t["south_sec"]/3+90*1200),int(t["west_sec"]/3+180*1200)
        br,bc=r0//n+1,c0//n+1; w=(br*n,(br+1)*n,bc*n,(bc+1)*n)
        hh=np.asarray(la.window(*w)); top=V._highest_within(cw,lv,*w); hi=V._highest_tides(np.isfinite(top),w[0],w[2],lv.cell_sec/3600)
        for i,j in np.argwhere(np.isnan(hh)&np.isfinite(top)&(top>0.3)&(top<hi)): cells.append((w[0]+i,w[2]+j))
    got=[]
    for k in rng.permutation(len(cells))[:3]:
        r,c=map(int,cells[k]); T._held_from_afar(la,r,c,6.1)
        got.append(((round((r+.5)/1200-90,4),round((c+.5)/1200-180,4)),run(W.test_truth_7_1095b_no_land_is_seen_from_afar_where_the_harbour_has_none,cw,h)))
        a=la._array(r//512,c//512); a[r%512,c%512]=0
    print(h,"cells of ground that covers",len(cells),got,"| put right again:",run(W.test_truth_7_1095b_no_land_is_seen_from_afar_where_the_harbour_has_none,cw,h),flush=True)
