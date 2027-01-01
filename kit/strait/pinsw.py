import sys, math, yaml; sys.path[:0]=['.','tools','tests']
import numpy as np
from pathlib import Path
from freesail.world.chart import load_chart
import build_heights as bh, build_charts as bc, dem_reader
m=yaml.safe_load(open('data/charts/manifest.yaml')); ch=load_chart('strait'); cache=Path('/KIT/dem-cache')
works={w['id']:w for w in yaml.safe_load(open('data/charts/works/strait.yaml'))['works']}
layer=[x for x in ch.heights if x.key=='1s'][0]
for piece in ('gibraltar','tarifa','ceuta','tangier'):
    sp=bh.PIECES[piece]; box=sp['box']; log=[]
    recs=bh.fetch_tiles(sp['tiles'],cache,m,False,log); mos=dem_reader.DemMosaic.read([cache/r['file'] for r in recs])
    lat=np.arange(math.ceil(box['south']*3600),math.floor(box['north']*3600)+1); lon=np.arange(math.ceil(box['west']*3600),math.floor(box['east']*3600)+1)
    LA,LO=np.meshgrid(lat,lon,indexing='ij'); v=layer.window(int(lat[0])+90*3600,int(lat[-1])+90*3600+1,int(lon[0])+180*3600,int(lon[-1])+180*3600+1); held=np.isfinite(v)
    raw=mos.at(LA,LO)+bh.at_points(bc.mean_level_grid(box),LA/3600.,LO/3600.); top=bh.at_points(bh.highest_tide_grid(box),LA/3600.,LO/3600.)+.1; raw=np.maximum(raw,top)
    anyarea=np.zeros(LA.shape,bool)
    for x in works.values(): anyarea|=bh._in_box(LA,LO,x['area'])
    for wid,w in works.items():
        a=bh._in_box(LA,LO,w['area'])
        b=w['area']
        if not (a&held).any() or not (box['south']<=b['south'] and b['north']<=box['north']+.002): 
            if (a&held).any(): print('partly',piece,wid)
            if not (a&held).any(): continue
        r=60/3600; big=bh._in_box(LA,LO,{'south':b['south']-r,'north':b['north']+r,'west':b['west']-r*1.3,'east':b['east']+r*1.3}); ring=big&~anyarea&held
        print(f'    "{wid}": ("{piece}", {{"area": ({int((a&held).sum())}, {round(float(v[a&held].mean()),3)}), "ring": ({int(ring.sum())}, {round(float(v[ring].mean()),3)})}}, {round(float(raw[a&held].mean()),3)}),')
