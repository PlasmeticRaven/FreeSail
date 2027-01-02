# los.py TREE: on that day, by my own line on the chart (depth below nothing = land), which sails had no land between them and her and when, 7,000 to 11,000 s
import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import tests.test_known_truths as T,collections
from freesail.world.geo import bearing_and_distance as bd,destination
w=T._harbour_game("data/scenarios/dispatches-falmouth.yaml"); T._said(w,"go below"); w.run(6000); O=collections.defaultdict(list)
while w.clock.tick<11400:
    w.run(120)
    for v in w.vessels.vessels:
        if v.position is None or v.name=='Sherbourne': continue
        b,d=bd(w.position,v.position)
        if d>24*1852: continue
        land=sum((w.chart.depth_at(destination(w.position,b,m)) or 1)<0 for m in range(200,int(d),150))
        O[v.name].append((w.clock.tick,round(d/1852,1),land))
for n,L in O.items():
    c=[x for x in L if x[2]==0]; print(t,n,'clear of land',len(c),'of',len(L),'first',c[:1],'last',c[-1:], 'all' if len(c)==len(L) else [x[0] for x in c][:20])
for e in w.log:
    if e.kind=='lookout.sighting' and str(e.data.get('id','')).startswith('sail:') and e.tick>6000:
        x=next((v.name for v in w.vessels.vessels if str(getattr(v,'id',''))==e.data['id'][5:] or getattr(v,'key','')==e.data['id'][5:]),'?'); print('   hail',e.tick,e.data['id'],x)
