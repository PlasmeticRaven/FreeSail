import sys,os,json,collections; sys.path.insert(0,os.getcwd()); M=sys.argv[1]
from datetime import datetime; from pathlib import Path
from freesail.api.session import make_world,ship_factory; from freesail.core.world import Scenario; from freesail.core import replay as P
from tests.test_brains import put
F=Path(os.environ['S'])/'b2s'
def mk(seed): 
    w=make_world(seed,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=8,crewed={'cap':9})); w.submit('heave to'); w.run(5); return w
KIND=[('merchant brig','Britain'),('merchant brig','France'),('merchant brig','Spain'),('corvette','Britain'),('corvette','France'),('frigate','France'),('brig-sloop','Spain'),('brig-sloop','Britain'),('cutter','France'),('privateer schooner','France'),('schooner','Britain'),('lugger','France'),('xebec','Spain'),('seventy-four','Britain')]
def sur(n): return n.split()[-1]
if M=='seeds':
    tot=collections.Counter(); pair=[]; other=[]; sk=0
    for seed in map(int,sys.argv[2].split(',')):
        for d,n in KIND:
            w=mk(seed); e=w.world_order(f'ship: a {d} "Ariel" of {n} at 49 30.3 N 5 29.6 W, bound for Falmouth, intent: bound for Falmouth','t')
            if e.data.get('result')!='done': other.append((d,n,e.text[:80])); continue
            w.run(61); c=w.vessels.find('Ariel').crew
            if c is None: other.append((d,n,'no crew')); continue
            ppl=[(p.name,p.role) for p in c.people.people]; cn=collections.Counter(sur(x) for x,_ in ppl); tot[d,n]+=1; tw=[s for s,k in cn.items() if k>1]
            full=collections.Counter(s.name for s in c.ship.extra['crew'].sailors); dd=[k for k,v in full.items() if v>1]
            if tw: pair.append((seed,d,n,[x for x in ppl if sur(x[0]) in tw]))
            if dd: other.append((seed,d,n,'two hands of one whole name',dd[:3]))
            if seed==7: print(d,n,[f'{a} {b}' for a,b in ppl][:7])
    print('ships',sum(tot.values()),'with a pair',len(pair)); [print('  PAIR',x) for x in pair[:12]]; print(set(map(str,other)) if len(other)<12 else other[:12])
def who(w,n='Nancy'): return [(p.name,p.role) for p in w.vessels.find(n).crew.people.people]
if M=='mk':
    w=mk(7); w.world_order('ship: a merchant brig "Nancy" of Britain at 49 30.3 N 5 29.6 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(61); w.submit('hail her: who commands?'); a=next(p for p in w.vessels.find('Nancy').crew.people.people if p.role=='carpenter').name; e=w.world_order(f'say as {a}: "Good day."','t'); w.run(60); print(who(w),e.text[:120]); P.save_to_file(w,F/f'{sys.argv[2]}.json'); print('mark',w.__dict__.get('nations_names_from',getattr(w,'nations_names_from','none')))
if M=='open':
    import shutil; n=sys.argv[2]
    for how in('checkpoint','replay','until'):
        g_=F/f'{n}-{how}.json'; shutil.copy(F/f'{n}.json',g_); shutil.copy(P.checkpoint_path(F/f'{n}.json'),P.checkpoint_path(g_)) if how=='checkpoint' else P.checkpoint_path(g_).unlink(missing_ok=True)
        g,r=P.load_report(g_,ship_factory,**({'until_tick':100} if how=='until' else {})); print(how,'->',r.how,'|',' '.join(r.words if isinstance(r.words,(list,tuple)) else [str(r.words)])[:600]); print('   ',who(g))
        e=g.world_order('ship: a merchant brig "Ann" of Britain at 49 30.6 N 5 29.0 W, bound for Falmouth, intent: bound for Falmouth','t'); g.run(61); print('    met after:',who(g,'Ann')[:6]); P.save_to_file(g,F/f'{n}-again.json'); h,r2=P.load_report(F/f'{n}-again.json',ship_factory); P.checkpoint_path(F/f'{n}-again.json').unlink(); k,r3=P.load_report(F/f'{n}-again.json',ship_factory); print('    saved again: by checkpoint the same',who(h)==who(g),'by replay',who(k)==who(g),who(k,'Ann')==who(g,'Ann'),[x[:160] for x in (r3.words if isinstance(r3.words,(list,tuple)) else [])][-1:])
