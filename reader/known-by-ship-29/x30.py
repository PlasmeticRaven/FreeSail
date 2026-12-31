import sys,os,json; sys.path.insert(0,os.getcwd()); O='SCRATCH/out29/'
from freesail.core import replay; from freesail.api.session import ship_factory
f=lambda w:[(t.name,t.keeper,t.keeper_home) for t in w.registry.things]
w,r=replay.load_report(O+'two-m0-letters-end.end.json',ship_factory); print('letters lost on the trunk, read here:',r.how,f(w),w.submit('read the letter').text[:110]); w.run(300); print(' later',f(w))
p=O+'two-m0-read.end.json'; w,r=replay.load_report(p,ship_factory); print('read/give save by checkpoint:',r.how,f(w))
d=json.load(open(p)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; q=O+'as-old.json'; json.dump(d,open(q,'w'))
for anyway in(False,True):
    try: w,r=replay.load_report(q,ship_factory,anyway); print('by its acts',anyway,r.how,f(w)); print('   ',[x[:300] for x in r.words][:6])
    except Exception as e: print('by its acts',anyway,type(e).__name__,str(e)[:300])
