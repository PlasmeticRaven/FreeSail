# far ships taken out of a set by each road, M0/N0 with a captain's judgement and M1/N1 with only a goal: where each is, hour by hour, and in a save made after it, loaded three ways and run on.  roads.py DIR ROAD HOURS [LOADS]
import sys,json,math,pathlib,yaml; sys.path.insert(0,'.')
from freesail import units
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world import squadrons as Q, signals as SG
from freesail.world.geo import bearing_and_distance
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True); road,H=sys.argv[2],int(sys.argv[3]); T=600
sc=yaml.safe_load(open('data/scenarios/convoy-six.yaml'))
sc.pop('standing_orders',None); sc['crewed']={'cap':4}
def ship(n,lat,lon,intent,sq,goal='bound for the Start',desc='merchant brig'):
    d=dict(id=n.lower(),description=desc,name=n,nation='britain',position=f'49 {lat} N 5 {lon} W',goal=goal,colours='shown',squadron=sq)
    if intent: d['intent']=intent
    return d
B='bound for the Start'
sc['ships']=[ship('Harpy','38.0','11.0','convoy the trade from Falmouth to the Start','trade',desc='brig-sloop')]+[ship(f'M{i}',f'{37.8-.2*i:.1f}',f'{11.2+.2*i:.1f}',B if i%2==0 else '','trade') for i in range(5)]+[ship('Fly','30.0','11.0','convoy the trade from Falmouth to the Start','second',desc='brig-sloop'),ship('K0','29.7','11.4',B,'second')]+[ship(f'N{i}',f'{44.5-.2*i:.1f}',f'{11.7+.2*i:.1f}',B,'mine') for i in range(3)]
f=lambda i,n,c,m:dict(id=i,name=n,kind='convoy',commander=c,members=m,formation='order of sailing',columns=2,interval_cables=2,goal='convoy the trade from Falmouth to the Start')
sc['squadrons']=[f('trade','the trade','harpy',['harpy','m0','m1','m2','m3','m4']),f('second','the second','fly',['fly','k0']),f('mine','mine','the ship',['n0','n1','n2'])]
sc['ships']=[x for x in sc['ships'] if x['squadron']=='mine' or (road=='join' and x['squadron']=='second')]; sc['squadrons']=[q for q in sc['squadrons'] if q['id']=='mine' or (road=='join' and q['id']=='second')]
y=D/f'{road}.yaml'; y.write_text(yaml.safe_dump(sc)); names=['n0','n1']
def at(w,how):
    get=lambda i:w.vessels.get(i)
    if how=='signal' and get('harpy'): S=get('harpy'); books=SG.books_for_nation(w.nations,'britain'); e,q=books.find('the convoy to disperse','convoy'); SG.make_hoist(SG.vessel_locker(S),books,e,q,S.id,int(w.clock.tick))
    if how=='lost':
        for sq in w.squadrons.sets:
            sq.goal=''
            for i in names:
                if i in sq.members: sq._lost(w,i)
ot=Q.Squadrons.tick
def tick(self,world):
    if road in('signal','lost') and int(world.clock.tick)//60==T//60: at(world,road)
    return ot(self,world)
Q.Squadrons.tick=tick
ORD={'detach':['squadron "the trade": detach M0','squadron "the trade": detach M1','squadron "mine": detach N0','squadron "mine": detach N1'],
 'dissolve':['squadron "the trade": dissolve','squadron "mine": dissolve'],'signal':[],'lost':[],
 'join':[f'squadron "the second": join {x}' for x in('M0','M1','N0','N1')],
 'command0':['squadron "the trade": commander M0','squadron "mine": commander N0'],'command1':['squadron "the trade": commander M1','squadron "mine": commander N1'],
 'division':['squadron "the trade": detach M0, M2 as the van division under M0','squadron "mine": detach N1, N2 as the van division under N1'],
 'new':['squadron: "a new one" of britain under M1 with M0, bound for the Start'],
 'anchor':['ship "N0": under the orders of nobody','ship "N1": under the orders of nobody'],'none':[]}
def show(w,t):
    out=[f"awake {[(i,getattr(w.vessels.get(i).crew,'awake',None)) for i in names if w.vessels.get(i)]} logs {[(k,h.log.digest()[:12],len(h.log.all())) for k,h in w.hulls.items()]} places {hash(repr([(v.id,v.position.lat_deg,v.position.lon_deg,v.state,v.plan) for v in w.vessels.vessels]))}"]
    for i in names:
        v=w.vessels.get(i)
        if v is None: out.append(f'{i}: GONE'); continue
        o=type(v.position)(50.2217,-3.6417); b,d=bearing_and_distance(v.position,o); q=w.squadrons.of(i); p=v.plan
        out.append(f"{i}: {d/1852:.1f} nm off the Start, {v.speed_kn:.1f} kn {v.state!r} {'set '+q.id if q else 'alone'} plan {[(l[0],)+tuple(x for x in l[1:] if isinstance(x,(str,float)))for l in p][:1]}..{(p[-1][-1] if p else None)} n{len(p)}")
    print(t,*out,sep='\n    ',flush=True)
sf=load_scenario(str(y)); w=make_scenario_world(sf); begin(w,sf); w.run(T-w.clock.tick); show(w,'before')
for o in ORD[road]:
  if 'the trade' in o or ' M' in o: continue
  print('  ',w.world_order(o,'the test').text[:140])
if road=='signal':print('  ',w.submit('make the signal: the convoy to disperse').text[:160])
w.run(120); show(w,'two minutes on'); w.run(480)
pos=lambda g:{v.id:(round(v.position.lat_deg,9),round(v.position.lon_deg,9),v.state,repr(v.plan)[:300]) for v in g.vessels.vessels}
if len(sys.argv)>4:
    j=D/f'{road}.json'; replay.save_to_file(w,j); d=json.loads(j.read_text()); a=pos(w); gs={}
    for how in('checkpoint','transcript','acts'):
        try:
            if how=='checkpoint': g,r=replay.load_report(j,ship_factory)
            else: b=d['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q=D/f'{road}-q.json'; q.write_text(json.dumps(d|{'build':b,'builds':[b]})); g,r=replay.load_report(q,ship_factory)
            print('load',how,'same places',pos(g)==a,[x for x in a if pos(g).get(x)!=a[x]],[l[:200] for l in r.words if 'part' in l]); gs[how]=g
        except Exception as e: print('load',how,type(e).__name__,str(e)[:300])
    w.run(3600); [ (g.run(3600),print('an hour on',h,'same',pos(g)==pos(w),flush=True)) for h,g in gs.items()]
    H-=1
for h in range(H): w.run(3600); show(w,f'tick {w.clock.tick}')
