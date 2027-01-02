import sys,os; sys.argv=[sys.argv[0],'x']+sys.argv[1:]; exec(open(os.environ['S']+'/b2s/popes.py').read().split("if M=='seeds'")[0])
import json
out={}
for seed in (7,3,11):
    for d,n in KIND:
        w=mk(seed); w.world_order(f'ship: a {d} "Ariel" of {n} at 49 30.3 N 5 29.6 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(61); c=w.vessels.find('Ariel').crew; s=c.ship
        out[f'{seed} {d} {n}']=dict(renamed=s.extra['crew'] is not None and getattr(s.extra['crew'],'spec',None) is not s.spec.crew, folk=[(x.id,x.name,repr({k:v for k,v in vars(x).items() if k!='name'})) for x in s.extra['crew'].sailors], ppl=[(p.name,p.role) for p in c.people.people])
json.dump(out,open(sys.argv[2],'w'))
