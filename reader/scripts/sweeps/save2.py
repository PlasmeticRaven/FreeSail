from lib import *
from pathlib import Path
from freesail.core import replay as R
from freesail.api.session import ship_factory
f=Path(os.environ['S'])/'sw'/'here.json'
def st(w,t): v=w.vessels.find('Renard'); print('  ',t,w.clock.tick,'kn',kn(w),sw(w),'men',sum(c.at=='sweeps' for c in w.ship.extra['crew'].sailors),'| hers',sw(v.crew) if v and v.crew else None,round(w.position.lat_deg,6),w.log.digest()[:12])
w=sea('xebec',at=(49.5,-5.4),hour=8,kn=0,frm=270); w.submit('set plain sail')
r=w.world_order('ship: a privateer xebec "Renard" of France at 49 30.0 N 5 21.0 W, patrolling off the Lizard within 40 miles, intent: cruise for prizes off the Lizard within 40 miles','the test'); print(r.text[:150])
w.run(600); w.submit('sweep her'); w.run(300); w.submit('steer 90'); w.run(1500); w.submit('beat to quarters'); w.run(600); w.submit('in sweeps'); w.run(40); st(w,'saved, half laid in'); R.save_to_file(w,f); w.submit('belay the sweeps'); w.run(3600); st(w,'played on'); 
cp=R.checkpoint_path(f); off=Path(str(cp)+'.off')
for how in ('checkpoint','replay','until'):
    if how=='replay': cp.rename(off)
    try:
        w,rep=R.load_report(f,ship_factory,**({'until_tick':2000} if how=='until' else {})); print('##',how,rep.how,'|',' / '.join(rep.words)[:300]); st(w,'opened')
        if how!='until': w.submit('belay the sweeps'); w.run(3600); st(w,'played on')
    except Exception as e: print('##',how,type(e).__name__,str(e)[:300])
    if off.exists(): off.rename(cp)
