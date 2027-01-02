exec(open(__import__('os').environ['S']+'/dz/f.py').read())
from pathlib import Path
from freesail.core import replay as P; from freesail.api.session import ship_factory
import shutil
F=Path(os.environ['S'])/'dz'
def scene(*o):
    w=_sea_at(49.5,-5.5,FR,datetime(1805,6,12,10,0),climatology=True,crewed={'cap':1}); w.submit('heave to'); w.run(300); w.submit('beat to quarters'); w.submit('cast loose the guns'); w.submit('load with round shot'); w.run(1500)
    w.world_order('ship: a corvette "Gloire" of France at 49 30.0 N 5 29.6 W, bound for Falmouth, intent: cruise for prizes off the Lizard within 10 miles','t'); w.run(61); q(w,'engage the corvette to starboard','marines fire at will',n=120); w.run(60)
    for x in o: q(w,x,n=150); w.run(30)
    return w
def on(g,x,*o):
    for k in o: g.submit(k); g.run(20)
    g.run(300); b=battery_of(g.ship); print('  ',x,'mark',b.target,str(b.mode),'| ',[(e.kind,e.text[:60]) for e in g.log if e.tick>g.clock.tick-400 and e.kind.startswith(('guns','crew.q','crew.p'))][-3:],g.log.digest()[:10])
if M=='mk': w=scene(*[a for a in sys.argv[3].split('|') if a]); P.save_to_file(w,F/f'{sys.argv[2]}.json'); on(w,'on',*sys.argv[4].split('|'))
if M=='open':
    n=sys.argv[2]
    for how in ('checkpoint','replay'):
        g_=F/f'{n}-{how}.json'; shutil.copy(F/f'{n}.json',g_); 
        if how=='checkpoint': shutil.copy(P.checkpoint_path(F/f'{n}.json'),P.checkpoint_path(g_))
        else: P.checkpoint_path(g_).unlink(missing_ok=True)
        try: g,r=P.load_report(g_,ship_factory)
        except Exception as e: print('  ',how,'NOT LOADED',type(e).__name__,str(e)[:300]); continue
        print('  ',how,'->',r.how,'|',' '.join(str(r.words).split())[:420]); on(g,how,*sys.argv[3].split('|'))
if M=='boarded':
    for act in ('disengage','pipe down'):
        PN[0]=.01; w,f,_=fight(); go(w,f,20); c=f.crew; print(c.submit('grapple her').text[:100]); go(w,f,40); e=c.submit('board her'); print(e.text[:160]); w.run(5); q(w,act); w.run(400); log(w,w.clock.tick-460,'board|struck|carried|repel|disen|pipe',lim=12,n=190); print(bt(w))
