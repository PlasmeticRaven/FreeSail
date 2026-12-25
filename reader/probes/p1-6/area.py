import sys,numpy as np,collections; sys.path[:0]=["."]
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.geo import Position,bearing_and_distance
from freesail.world.regimes import tide_span
from freesail.world.tide import load_tide
ch=load_chart("channel-west"); layer=V._layer(ch,"2"); lv=V._level_of(ch,layer.step_sec); B=V.BLOCK; T=load_tide(); done=set(); g=collections.defaultdict(list)
for b in layer.boxes:
    f=lambda x,o:int((x+o)*3600/layer.step_sec)//B
    for r in range(f(b["south"],90),f(b["north"],90)+1):
        for c in range(f(b["west"],180),f(b["east"],180)+1):
            if (r,c) in done: continue
            done.add((r,c)); w=(r*B,r*B+B,c*B,c*B+B); hts,land,built=V._block(ch,"2",r,c)
            if not np.isfinite(hts).any(): continue
            top=V._highest_within(ch,lv,*w); ok=np.isfinite(hts)&np.isfinite(top)&(top<9.4)&(hts>top+.05)
            for i,j in zip(*np.nonzero(ok)):
                p=Position((w[0]+i+layer.offset)*layer.step_sec/3600-90,(w[2]+j+layer.offset)*layer.step_sec/3600-180); H=tide_span(T,p)[1]
                if top[i,j]<H<hts[i,j]: g[(round(p.lat_deg,1),round(p.lon_deg,1))].append((p,float(hts[i,j]),float(top[i,j]),H))
cas=ch.features["grand-chateau-aux-anglois"].position; print("total",sum(map(len,g.values())))
for k,v in sorted(g.items(),key=lambda x:-len(x[1])):
    near=min(ch.features.values(),key=lambda f:bearing_and_distance(v[0][0],f.position)[1]); print(" ",k,len(v),"cells; heights %.1f-%.1f, finest %.1f-%.1f, tide %.1f"%(min(x[1] for x in v),max(x[1] for x in v),min(x[2] for x in v),max(x[2] for x in v),v[0][3]),"by",near.name,"| nearest the Castle of Bas %.1f miles"%(min(bearing_and_distance(cas,x[0])[1] for x in v)/1852))
