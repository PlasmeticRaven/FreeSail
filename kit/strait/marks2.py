import sys, os, yaml; sys.path[:0]=[os.getcwd(), '/KIT/p147/strait']
import numpy as np, dempic
from freesail.world.chart import load_chart
from freesail.world.geo import Position
C=load_chart('strait'); d=yaml.safe_load(open('data/charts/features/strait.yaml'))
for f in d['features']:
    z=C.elevation_at(Position(f["lat_deg"],f["lon_deg"])); z=float("nan") if z is None else z; m=float(dempic.sample(np.array([f['lat_deg']]),np.array([f['lon_deg']]))[0]); la=f['lat_deg']; lo=f['lon_deg']
    k=1/111195; near=dempic.sample(*np.meshgrid(la+np.arange(-300,301,30)*k, lo+np.arange(-300,301,30)*k/0.81, indexing='ij')).max()
    print(f"{f['id']:30.30} {f['kind']:9} {la:.4f} {lo:.4f} chart {z:7.1f} model {m:6.1f} (to {near:5.0f} within 300 m) h {f.get('height_m')} dr {f.get('dries_m')} dep {f.get('depth_m')} | {str(f.get('fix') or '')[:110]}")
