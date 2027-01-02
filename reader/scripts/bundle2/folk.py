import os; exec(open(os.environ['S']+'/b2s/lib.py').read())
from freesail.world.captains import *
out={}
for d,n in (('corvette','france'),('frigate','france'),('brig-sloop','spain'),('merchant brig','france'),('merchant brig','britain'),('merchant brig','united-states'),('merchant brig','portugal'),('privateer schooner','france'),('cutter','france'),('corvette','britain'),('xebec','spain'),('frigate','batavian-republic'),('frigate','denmark')):
    w=sea(); 
    try: v=put(w,d,n,at(w,90,.3),'bound for Falmouth',intent='cruise for prizes off the Lizard within 10 miles',name='Ariel')
    except Exception as e: print('no',d,n,str(e)[:80]); continue
    w.run(61); c=v.crew.ship.extra['crew']
    import dataclasses
    rows=[]
    for s in c.sailors:
        r={k:(str(x)) for k,x in (dataclasses.asdict(s) if dataclasses.is_dataclass(s) else s.__dict__).items()}; rows.append(r)
    out[f'{d}/{n}']=dict(rows=rows,people=[(p.name,p.role) for p in v.crew.people.people])
json.dump(out,open(sys.argv[1],'w'))
