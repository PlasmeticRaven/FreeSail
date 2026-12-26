import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
import yaml
c=load_chart('atlantic-east')
import subprocess; old=sys.argv[1]
P='san-sebastian-de-la-gomera collo le-havre porto-farina alderney ivica maddalena st-pauls-bay tabarka bizerta dunkirk la-goletta naples reggio st-peter-port almeria tarifa trapani gaeta angra licata horta le-palais lagos carloforte tangier'.split()
sys.path.insert(0,'.'); from pathlib import Path
from freesail.world.geo import Position as Q
F={x['id']:x for f in Path('data/charts/features').glob('*.yaml') for x in (yaml.safe_load(open(f)) or {}).get('features',[])}
G={x['id']:x for f in Path(old+'/data/charts/features').glob('*.yaml') for x in (yaml.safe_load(open(f)) or {}).get('features',[])}
n=0
for k in P:
    y=yaml.safe_load(open(port_files()[k])); a=y['anchorage']; fig=a.get('depth_fathoms') or F.get(a.get('feature'),{}).get('depth_fathoms')
    yo=yaml.safe_load(open(f'{old}/data/ports/{k}.yaml'))['anchorage']; g=G.get(yo.get('feature'),yo); o=Q(g['lat_deg'],g['lon_deg'])
    d=c.depth_at(o)/1.8288; s=fig-d>max(1,fig/4); n+=s; print(k,fig,'%.1f'%d,s)
print(n,len(P))
