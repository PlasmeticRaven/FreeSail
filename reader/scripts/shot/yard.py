import sys,os,re,tempfile; sys.path.insert(0,os.getcwd())
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
seed=int(sys.argv[1]); y=open('data/scenarios/first-action.yaml').read()
y=y.replace('data/ships/cutter.yaml','data/ships/frigate-36.yaml').replace('  fit: carronades\n','').replace('description: cutter, name: Renard, nation: france, fit: long guns','description: frigate, name: Renard, nation: france').replace('49 46.9 N 5 16.4 W','49 47.7 N 5 17.6 W').replace('cruise for prizes off the Lizard within 10 miles','cruise off the Lizard within 10 miles')
p=os.path.join(os.environ['S'],'ga',f'y-{os.getpid()}.yaml'); open(p,'w').write(y); sf=load_scenario(p); w=make_scenario_world(sf,seed=seed); begin(w,sf); v=w.vessels.find('Renard')
for k in range(75):
    w.run(60)
    if v.struck or w.ship.extra.get('struck'): break
for n,L in (('ours',w.log),('hers',v.crew.log if v.crew else [])):
    a=[(e.tick,e.text[:150]) for e in L if 'lower shrouds went' in e.text]; b=[(e.tick,e.text[:80]) for e in L if 'brace' in e.text and ('shot away' in e.text or 'parted' in e.text)]; c=[(e.tick,e.text[:90]) for e in L if 'shrouds' in e.text and 'shot away' in e.text and 'lower shrouds went' not in e.text]
    print(os.path.basename(os.getcwd()),seed,n,'came in lines',a[:5],len(a),'| braces shot',len(b),b[:3],'| shrouds shot',len(c),c[:2])
os.remove(p)
