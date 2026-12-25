import sys,os; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world import tide as T, regimes as R
from freesail.world.ports import load_port, port_files
from freesail.world.geo import bearing_and_distance as bd
c=load_chart("atlantic-east"); t=T.load_tide(); p=load_port(port_files()["falmouth"],c); a=p.anchorage.position
print("anchorage %.5f %.5f"%(a.lat_deg,a.lon_deg),"depth %.2f"%c.depth_at(a),"tide span",[round(x,2) for x in R.tide_span(t,a)])
for s in ("seventy-four","three-decker","sixty-four","razee-44","frigate-36"):
    fig=R.figures_of_file(f"data/ships/{s}.yaml"); lo,hi=R.tide_span(t,a)
    r=R.swinging_circle_m(c.depth_at(a),lo,hi,fig); w,where=R.on_her_circle(c,t,a,fig)
    b=R.berth_for(c,t,a,fig)
    print(s,"draught %.2f len %.1f cable %.0f circle %.0f m"%(fig.draught_m,fig.length_m,fig.cable_m,r),"least under keel %.2f at %.5f %.5f (%.0f m, %03.0f)"%(w,where.lat_deg,where.lon_deg,bd(a,where)[1],bd(a,where)[0]),"berth",None if b is None else "%.5f %.5f %.0f m %03.0f"%(b.lat_deg,b.lon_deg,bd(a,b)[1],bd(a,b)[0]))
