from lib import *
from pathlib import Path
from freesail.core import replay as R
from freesail.api.session import ship_factory
d=Path(os.environ['S'])/'sw'
m,name=sys.argv[1],sys.argv[2]
def st(w,t): print('  ',t,w.clock.tick,'kn',kn(w),'sweeps',sw(w),'at',round(w.position.lat_deg,5),round(w.position.lon_deg,5),'digest',w.log.digest()[:10]); 
if m=='make':
    S3=[ship('privateer xebec','Esperanza','spain',(49.62,-5.40),'cruise for prizes off the Lizard within 40 miles',colours='British'),ship('brig-sloop','Curieux','france',(49.58,-5.44),'cruise off the Lizard within 40 miles',colours='British'),ship('brig-sloop','Harpy','britain',(49.60,-5.36),'keep the station off the Lizard within 30 miles')]
    w=sea(name,at=(49.6,-5.4),kn=float(sys.argv[3]),frm=270,ships=S3); w.submit('set plain sail'); w.run(900)
    if len(sys.argv)>4: q(w,*sys.argv[4].split('|')); w.run(1500)
    st(w,'saved'); print('   crewed:',[(v.name,bool(v.crew)) for v in w.vessels.vessels] if hasattr(w.vessels,'vessels') else ''); R.save_to_file(w,d/f'{name}-{sys.argv[5] if len(sys.argv)>5 else "t"}.json'); w.run(3000); st(w,'played on')
else:
    f=d/f'{name}-{sys.argv[3]}.json'; cp=R.checkpoint_path(f); off=Path(str(cp)+'.off')
    for how in ('checkpoint','replay','until'):
        try:
            if how=='replay': cp.rename(off)
            w,rep=R.load_report(f,ship_factory,replay_anyway=True,**({'until_tick':1000} if how=='until' else {})); print('##',how,'->',rep.how,'|',' / '.join(rep.words)[:900]); st(w,'opened'); q(w,'the sweeps','sweep her') if len(sys.argv)>4 else None
            w.run((5400 if name!='x' else 0)-w.clock.tick) if 0 else w.run(3000); st(w,'played on')
        except Exception as e: print('##',how,type(e).__name__,str(e)[:400])
        finally:
            if off.exists(): off.rename(cp)
