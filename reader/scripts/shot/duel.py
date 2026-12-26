# a played duel between two ships of one kind, both by their rules captains; every person hurt written down with the hit's kind, and MY OWN reading of where that person was, from the quarter bill and the post alone. duel.py <ourship> <their description> <seed> <minutes> [out]
import sys,os,json; sys.path.insert(0,os.getcwd())
from collections import Counter
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.combat import hits as H, small_arms as SA
ours,theirs,seed,mins=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); out=sys.argv[5] if len(sys.argv)>5 else None; charge=os.environ.get('CHARGE')
y=open('data/scenarios/first-action.yaml').read()
y=y.replace('data/ships/cutter.yaml',f'data/ships/{ours}.yaml').replace('  fit: carronades\n','').replace('description: cutter, name: Renard, nation: france, fit: long guns',f'description: {theirs}, name: Renard, nation: france').replace('49 46.9 N 5 16.4 W','49 47.7 N 5 17.6 W').replace('cruise for prizes off the Lizard within 10 miles','cruise off the Lizard within 10 miles')
import tempfile; p=os.path.join(os.environ['S'],'ga',f'sc-{ours}-{os.getpid()}.yaml'); open(p,'w').write(y)
sf=load_scenario(p); w=make_scenario_world(sf,seed=seed); begin(w,sf); v=w.vessels.find('Renard')
L=[]; cur=[None]; rc=H._casualties; rh=H.hit_man
def where_of(ship,s):
    q=ship.extra.get('quarters'); post=s.post or ''
    if q is None or not q.at_quarters: return 'not at quarters'
    for gc in q.crews.values():
        if s in gc.members:
            d=next((ship.guns[g.id if hasattr(g,'id') else g].deck for g in gc.guns if (g.id if hasattr(g,'id') else g) in ship.guns),None)
            if s.at is not None and s.at!=gc.key: return f'lent:{s.at}'
            return f'gun:{d}'
    for n,m in q.divisions.items():
        if s in m: return f'div:{n}'
    return f'post:{post}' if post else 'untold'
def cas(ship,keeper,mean,x_m,where,rng,tick,**k):
    cur[0]=(where,k.get('deck'),k.get('below'),round(x_m,1)); 
    try: return rc(ship,keeper,mean,x_m,where,rng,tick,**k)
    finally: cur[0]=None
def hm(ship,s,killed,rng,tick,how=''):
    c=cur[0] or ('musket',None,None,0); L.append((tick,ship.name,c[0],str(c[1]),bool(c[2]),s.id,s.name,where_of(ship,s),bool(killed),how)); return rh(ship,s,killed,rng,tick,how)
H._casualties=cas; H.hit_man=hm
if charge:
    def doub(b):
        try: b.want_charge
        except Exception: pass
st=None
for k in range(mins):
    w.run(60)
    if v.struck or w.ship.extra.get('struck'): st=w.clock.tick; break
T=Counter((x[2]+('/'+x[3] if x[3]!='None' else '')+('/under' if x[4] else ''),x[7].split(':')[0]+':'+x[7].split(':')[-1] if x[7].startswith(('gun','div')) else x[7]) for x in L)
print(os.path.basename(os.getcwd()),ours,seed,'struck',st,'hurt',len(L),'killed',sum(x[8] for x in L),'rounds',w.ship.extra['battery'].rounds_fired,v.crew and v.crew.ship.extra['battery'].rounds_fired)
for (a,b),n in sorted(T.items()): print('   ',a,'|',b,n)
if out: 
    json.dump(L,open(out+'.hurt','w')); from freesail.core import replay as R; R.save_to_file(w,out+'.json')
os.remove(p)
