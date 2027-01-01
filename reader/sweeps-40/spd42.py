import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from freesail import units
from freesail.core.world import Scenario; from freesail.api.session import make_world
from freesail.world.ships import sweeps_kn_of
from freesail.physics.oars import sweeps_carried
W=sys.argv[1].split(','); 
def go(ship,fit,wind,sails,mins,order='sweep her',head=0.0):
    sc=Scenario(wind_from_deg=0.0,wind_speed_kn=wind,gustiness=0.0,variability=0.0,ship_heading_deg=head,ship_speed_kn=0.0,position={"lat_deg":49.0,"lon_deg":-8.0},chart='atlantic-east',fit=fit)
    w=make_world(7,f'data/ships/{ship}.yaml',sc)
    if sails: w.submit('set plain sail')
    e=w.submit(order); w.submit(f'steer north'); out=[]
    p0=w.position; t0=0
    for m in mins:
        w.run(m*60-w.clock.tick); s=w.ship.extra.get('sweeps'); dy=(w.position.lat_deg-p0.lat_deg)*60
        out.append(f"{m}min u={w.ship.dyn.u*1.944:.2f} north {dy:.2f}nm" + (f" manned {s.manned}" if s and s.out else ' in'))
    return e.text[:110],out
for ship,fit in (('xebec',None),('brig',None),('cutter',None),('lugger',None),('privateer-schooner',None),('hermaphrodite-brig',None),('corvette-20',None),('polacre-of-war',None),('coastguard-tartane',None),('frigate-36','with sweeps'),('topsail-schooner','with sweeps')):
    if ship not in W: continue
    print('##',ship,'far pace',sweeps_kn_of(f'data/ships/{ship}.yaml',fit or ''))
    for wind,sails in ((0.0,False),(3.0,False),(8.0,False),(14.0,False),(16.5,False)):
        try: a=go(ship,fit,wind,sails,(20,60,180) if wind==0 else (20,60)); print('   head wind',wind,'sails' if sails else 'no sail',a[1],a[0] if 'not' in a[0].lower() else '',flush=True)
        except Exception as x: print('   ERR',repr(x)[:200])
