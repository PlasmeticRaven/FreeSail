"""pins.py: the Strait's heights tiles and works by value, for tests/test_heights.py. cwd = the tree"""
import sys, math, yaml; sys.path[:0]=['.','tools','tests']
import numpy as np
from pathlib import Path
from freesail.world.chart import load_chart, HEIGHT_LAYERS, HEIGHT_TILE_CELLS as n
import build_heights as bh, dem_reader
m=yaml.safe_load(open('data/charts/manifest.yaml'))['regions']['strait']['heights']; ch=load_chart('strait')
for key,tiles in m['tiles'].items():
    layer=[x for x in ch.heights if x.key==key][0]; step,_=HEIGHT_LAYERS[key]; span=int(step*n)
    for t in tiles:
        r0=(int(t['south_sec'])+90*3600)//span*n; c0=(int(t['west_sec'])+180*3600)//span*n
        w=layer.window(r0,r0+n,c0,c0+n); f=np.isfinite(w); print(f'    "{key}/{t["name"]}": ({int(f.sum())}, {round(float(w[f].mean()),2)}),')
