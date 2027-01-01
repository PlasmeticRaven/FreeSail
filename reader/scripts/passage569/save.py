from batch import *
from freesail.core import replay as R
from freesail.api.session import ship_factory
from pathlib import Path
f=Path(os.environ['S'])/'br/brest.json'; f2=f
def st(w,t):
    v,h=hull(w,'Sirene'); L=list(h.log); print('  ',t,w.clock.tick,h.captain.state,'legs at',h.captain.leg_i,'due',{r.name:r.next_due_tick-w.clock.tick for r in h.standing.book.rules if r.next_due_tick is not None},'bear',[e.tick for e in L if e.kind=='bearing.taken'],'ground',[e.tick for e in L if 'ground' in e.kind][:1],'anchor',[e.tick for e in L if e.kind=='ship.anchored'],'digest',h.log.digest()[:10])
if sys.argv[1]=='make':
    w=make('brest',180,15,3,[('frigate','Sirene','bound for Brest')]); w.run(2930); st(w,'saved'); R.save_to_file(w,f); w.run(5000); st(w,'trunk plays on')
else:
    cp=R.checkpoint_path(f); off=Path(str(cp)+'.off')
    for how in('checkpoint','replay','until'):
        try:
            if how=='replay': cp.rename(off)
            w,rep=R.load_report(f,ship_factory,replay_anyway=True,**({'until_tick':2400} if how=='until' else {})); print('##',how,'->',rep.how,'|',' / '.join(rep.words)[:600]); st(w,'opened'); w.run(8000-w.clock.tick); st(w,'played on')
        except Exception as e: print('##',how,type(e).__name__,str(e)[:300])
        finally:
            if off.exists(): off.rename(cp)
