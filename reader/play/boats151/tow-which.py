"""The merchant brig in a calm, her boat ahead to tow her: which boat? tow-which.py K"""
import sys,os,tempfile; A=sys.argv[:]; s=open(A[1]+'/reached.py').read().split("if 'new'")[0]; sys.argv=[A[0],A[1],'x']; exec(s)
t=open(K_+'/road.yaml').read().replace('NATION','britain').replace('data/ships/frigate-36.yaml','data/ships/merchant-brig.yaml').replace('from_deg: 320, knots: 14','from_deg: 320, knots: 1').replace('lat_deg: 50.4100, lon_deg: -3.4950','lat_deg: 50.4300, lon_deg: -3.4000'); t=''.join(l for l in t.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:')).replace('  - let go the best bower','  - steer north')
f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); f.write(t); f.close(); sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(f.name); w.run(300)
go(w,['tow her with the boat','the boat alongside','tow her with the long-boat'],600)
