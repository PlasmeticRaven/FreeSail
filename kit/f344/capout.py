"""capout.py OUT WIND HOUR [SHIP]: a rules captain weighs in Carrick Road on an intent for Brest; cwd the tree: how near the Black Rock, and how she ends in four hours"""
import sys,os,warnings,math; warnings.simplefilter('ignore'); sys.path.insert(0,os.getcwd())
import yaml, tempfile
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.world.geo import bearing_and_distance as BD
out,wd,h=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); ship=sys.argv[4] if len(sys.argv)>4 else 'topsail-schooner'
d=yaml.safe_load(open('data/scenarios/merchant-intent.yaml')); d.pop('ships',None)
d['intent']='bound for Brest'; d.pop('cargo',None); d['start']=f'1805-06-12T{h:02d}:00'; d['ship']['file']=f'data/ships/{ship}.yaml'; d['ship']['heading_deg']=wd
d['wind']={'gustiness':0.0,'variability':0.0}; d['weather']={'wind':[{'at':f'1805-06-12T{h:02d}:00','from_deg':wd,'knots':12}]}
p=tempfile.mktemp(suffix='.yaml'); yaml.safe_dump(d,open(p,'w'))
sf=load_scenario(p); w=make_scenario_world(sf); begin(w,sf); os.unlink(p)
rock=w.chart.feature('black-rock-falmouth').position; near=(9e9,0); res='still'; n=0
for m in range(1,241):
    w.run(60); b,r=BD(rock,w.position); near=min(near,(r,b))
    if os.environ.get('TALK'):
        for x in list(w.log)[n:]:
            if x.kind.split('.')[0] in ('helm','captain','order','ship') and 'eeway' not in x.text: print('  ',x.tick//60,x.kind,x.text[:170])
        n=len(w.log); print(m,'%.5f %.5f'%(w.position.lat_deg,w.position.lon_deg),'rock %.0f %.0f'%(r,b))
    if any(x.kind=='ship.aground' for x in w.log): res='AGROUND'; break
    if w.position.lat_deg<50.10: res='out'; break
s=f"{wd:3.0f} {h:2d} {ship} | {res} {m} | rock {near[0]:.0f} m bearing of her {near[1]:.0f} | {'at anchor' if w.at_anchor else ''} {[x.text[:70] for x in w.log if x.kind=='ship.aground'][:1]}"
print(s) if out=='-' else open(out,'a').write(s+'\n')
