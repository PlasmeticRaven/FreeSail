# old51.py TREE PLAY|READ: games saved on the trunk (no sweeps), opened on the sweeps' tree
import sys,os,json; S='SCRATCH'; t,mode=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at
from freesail.core import replay; from freesail.api.session import ship_factory
for ship in ('brig','xebec','cutter','frigate-36','topsail-schooner','merchant-brig'):
  for cap in (0,1):
    p=f'{S}/sw51/old-{ship}-{cap}.json'
    if mode=='PLAY':
        w=world_at({"lat_deg":49.95,"lon_deg":-5.0},f'data/ships/{ship}.yaml',340.0,1.0,datetime(1805,6,14,11,0),250.0,1.5,ports=["falmouth"])
        w.submit("set plain sail")
        if cap: w.captain.set_intent("bound for Falmouth")
        else: w.submit("get out the boat") ; w.submit("steer N")
        w.run(1500); replay.save_to_file(w,p); print(t,ship,cap,w.log.digest()[:10],"%.2f"%(w.ship.dyn.u*1.944))
    else:
        for how in ("checkpoint","acts"):
            f=p
            if how=="acts":
                d=json.load(open(p)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; f=p[:-5]+'-acts.json'; json.dump(d,open(f,'w'))
            w,r=replay.load_report(f,ship_factory); n=len(w.log); print(t,ship,"captain" if cap else "player",r.how,[x[:260] for x in r.words])
            e=w.submit("sweep her"); w.run(1200); print("    ",e.text[:120],"| %.2f kn"%(w.ship.dyn.u*1.944),[x.text[:110] for x in list(w.log)[n:] if 'weep' in x.text][:4])
