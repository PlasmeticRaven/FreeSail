import sys,os; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.core.replay import load_report
from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance
from freesail.core.world import Position
D="/scratch/p147/carta/save/"
for name in ("inside","outside"):
  for how in ("checkpoint","replay"):
    w,r=load_report(D+how+"/"+name+".json",ship_factory); n0=len(w.log)
    f=lambda: (round(w.position.lat_deg,5),round(w.position.lon_deg,5),"aground" if w.ground.aground else "afloat")
    print(name,how,"tick",w.clock.tick,f(),"depth",round(float(w.chart.depth_at(w.position)),1),r.words[-1][:260],flush=True)
    w.run(600); print("    ten minutes on",f(),[e.text[:150] for e in list(w.log)[n0:] if "ground" in e.kind or "strand" in e.kind][:4],flush=True)
