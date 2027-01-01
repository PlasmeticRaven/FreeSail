# eye35.py TREE : an observed world with weather of its own; the eye left still, sent far and back, and round a square
import sys,os,json,hashlib; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.api.sail_keys as K
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
from freesail.world.geo import destination
from freesail.core import replay; from freesail.api.session import ship_factory
def world():
    import yaml
    d=yaml.safe_load(open('data/scenarios/the-channel-observed.yaml')); d['weather']={'mode':'systems'} if 0 else d.get('weather',None); d.pop('weather')
    d.pop('wind',None); d['climatology']=True
    p=f'{S}/out35/obs-{t}.yaml'; yaml.safe_dump(d,open(p,'w')); sf=load_scenario(p); w=make_scenario_world(sf); begin(w,sf); return w
def wx(w):
    o={}
    for v in w.vessels.vessels.values() if isinstance(getattr(w.vessels,'vessels',None),dict) else w.vessels.vessels:
        pl=w.weather_plane(v.position); a=w.systems.surface_wind_at(pl[0]/1000,pl[1]/1000) if w.systems else None
        o[v.id]=(round(v.position.lat_deg,6),round(v.position.lon_deg,6),[round(x/1000,3) for x in pl],a and [round(float(x),4) for x in a])
    return o
R={}
for nm,path in {'still':[], 'far and back':['49 42 N 12 30 W','49 42 N 5 12 W'],'far':['40 N 15 W'],'square':['49 42 N 15 W','40 N 15 W','40 N 5 12 W','49 42 N 5 12 W']}.items():
    w=world(); w.run(600)
    for p in path: w.look_at(p)
    a=wx(w); w.run(3600); R[nm]=(a,wx(w)); b=w.own
    print(t,nm,'systems',bool(w.systems),'eye x,y km',round(b.ship.x/1000,2),round(b.ship.y/1000,2))
    for i in list(a)[:3]: print('   ',i,a[i],'| an hour on',R[nm][1][i])
    if path:
        q=f'{S}/out35/obs-{t}-{nm[:3]}.json'; replay.save_to_file(w,q)
        for how in('checkpoint','acts'):
            if how=='acts':
                d=json.load(open(q)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; json.dump(d,open(q,'w'))
            x,r=replay.load_report(q,ship_factory); same=wx(x)==wx(w); x.run(600)
            if how=='checkpoint': w2=x; 
            print('    save by',r.how,'same',same, [str(z)[:200] for z in r.words[1:]])
        w.run(600); print('    ten minutes on the same: checkpoint',wx(w2)==wx(w),'acts',wx(x)==wx(w))
    print('   ships where they were, against the eye still:', {i:[round(1000*abs(a-b)) for a,b in zip(R[nm][1][i][2],R['still'][1][i][2])] for i in list(R[nm][1])[:3] if i in R['still'][1]},'wind same',sum(R[nm][1][i][3]==R['still'][1][i][3] for i in R[nm][1] if i in R['still'][1]),'of',len(R[nm][1]))
