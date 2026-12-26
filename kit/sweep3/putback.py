"""For each port's anchorage: the figure and the water at the mark as it is; and, where the sweep moved it, at the old mark."""
import sys, subprocess, yaml
root=sys.argv[1]; sys.path.insert(0,root)
import os; os.chdir(root)
from freesail import units
from freesail.world import regimes
from freesail.world.chart import load_chart
from freesail.world.ports import load_port, port_files
from freesail.world.tide import load_tide
from freesail.world.geo import Position
chart,tide=load_chart("atlantic-east"),load_tide()
brig=regimes.figures_of_file("data/ships/merchant-brig.yaml")
rows=[]
import json; OLD=json.load(open(sys.argv[2]))
for key,path in port_files().items():
    spot=load_port(path,chart).anchorage
    fig=chart.feature(spot.feature_id).depth_fathoms if spot.feature_id else None
    if fig is None: continue
    w=chart.depth_at(spot.position)/units.FATHOM
    old=OLD[key]
    op=type(spot.position)(old[0],old[1])
    moved=abs(op.lat_deg-spot.position.lat_deg)+abs(op.lon_deg-spot.position.lon_deg)>1e-6
    ow=chart.depth_at(op)/units.FATHOM if moved else None
    rows.append((key,fig,w,ow, regimes.floats_on_her_circle(chart,tide,op,brig) if moved else None))
print("ports",len(rows),"moved",sum(r[3] is not None for r in rows))
print("OLD MARK PUT BACK UNDER THE NEW FIGURE")
for k,f,w,ow,fl in rows:
    if ow is not None:
        s=f-ow; short=s>max(1.0,f/4)
        print(f"{k:32s} fig {f:5.1f} new {w:5.1f} old {ow:5.1f} short by {s:5.2f} = {s/f:5.2f} 7-1126 {'SEES' if short else '-'} 7-1123 {'-' if fl else 'SEES'}")
for name,rule in (("1/5",lambda f:max(1.0,f/5)),("1/6",lambda f:max(1.0,f/6)),("1/8",lambda f:max(1.0,f/8)),("1fm",lambda f:1.0)):
    print("rule",name,"adds",[ (k,f,round(w,1)) for k,f,w,_,_ in rows if f-w>rule(f) and not f-w>max(1.0,f/4)])
