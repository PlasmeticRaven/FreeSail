import sys,os; S='SCRATCH'; os.chdir(S+'/'+sys.argv[1]); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
w=world_at({"lat_deg":49.935,"lon_deg":-5.21},heading=180.0,speed=1.0,ship=f'data/ships/{sys.argv[2]}.yaml',wind=90.0,wind_kn=2.5,start=datetime(1805,6,14,6,0),ports=['falmouth'])
w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); n=0
for k in range(480):
    w.run(60)
    for e in list(w.log)[n:]:
        if e.kind in('captain.state','helm.set','helm.order','ship.aground','nav.fix','lookout.land_ahead','helm.course_given') or 'By the captain' in e.text or 'danger' in e.text: print(f'  {e.tick//60}m {e.kind}: {e.text[:260]}')
    n=len(w.log)
    if k%20==0:
        a=w.navigation.account_now(); s=w.ship.extra.get('sweeps'); print(k,'%.4f,%.4f'%(w.position.lat_deg,w.position.lon_deg),'acct %.4f,%.4f'%(a.lat_deg,a.lon_deg),'u %.2f'%(w.ship.dyn.u*1.944),w.captain.state,s and s.pulling,flush=True)
    if events(w,'ship.aground'): break
