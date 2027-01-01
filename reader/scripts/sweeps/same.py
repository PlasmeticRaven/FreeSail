from lib import *
import hashlib
# a ship that carries sweeps and never touches them: her log beside the trunk's
for s in ('cutter','brig','xebec','privateer-schooner'):
    for k,frm in ((0,270),(2,270),(8,200),(16,300)):
        w=sea(s,at=(49.6,-5.2),hour=8,kn=k,frm=frm,crewed={'cap':0}); 
        for o,t in (('steer 290',30),('set plain sail',600),('steer 270',900),('steer 60',900),('tack',600),('steer 250',1200),('full and by',600),('wear ship',900),('heave to',600),('fill away',600),('steer 180',900)): w.submit(o); w.run(t)
        L=[(e.tick,e.kind,e.text) for e in w.log]; p=w.position; print('SAME',s,k,frm,len(L),hashlib.md5(repr(L).encode()).hexdigest()[:10],round(p.lat_deg,5),round(p.lon_deg,5)); open(os.environ['S']+f'/sw/same-{os.path.basename(os.getcwd())}-{s}-{k}.txt','w').write('\n'.join(map(str,L)))
