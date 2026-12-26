import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.geo import Position as Q,bearing_and_distance as BD
import yaml,glob
c=load_chart('atlantic-east')
F={}
for f in glob.glob('data/charts/features/*.yaml'):
    for x in (yaml.safe_load(open(f)) or {}).get('features',[]): F[x['id']]=x
def show(k,pat):
    a=load_port(port_files()[k],c).anchorage.position; print(k,a.lat_deg,a.lon_deg,'depth fm %.2f'%(c.depth_at(a)/1.8288))
    for i,x in F.items():
        if 'lat_deg' in x:
            b,d=BD(a,Q(x['lat_deg'],x['lon_deg']))
            if d<9000 and any(p in i for p in pat): print('  ',i,x['kind'],x['lat_deg'],x['lon_deg'],'bears true %.0f, %.2f nm = %.1f cables'%(b,d/1852,d/185.2))
show('girgenti',['girg','mole']); show('san-fiorenzo',['fior','forn','mortel','florent'])
