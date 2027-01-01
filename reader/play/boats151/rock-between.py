"""A charted rock a launch would strike lies between the ship and a second ship: the launch pulls for her. Places found by the chart. rock-between.py K N"""
import sys,math,os,tempfile; K_=sys.argv[1]; N=int(sys.argv[2]); exec(open(K_+'/scene.py').read())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.geo import destination,bearing_and_distance
c=load_chart('atlantic-east'); done=0; import yaml
base=yaml.safe_load(open(K_+'/road.yaml').read().replace('NATION','britain'))
def clear(p): return (c.depth_at(p) or 0)>9 and not c.dangers_about(p,120.0)
seen=set()
for port in sorted(port_files()):
    try: q=load_port(port_files()[port],c).anchorage.position
    except Exception: continue
    name_=load_port(port_files()[port],c).name
    for f in c.nearby(q,6000.0,('rock','ledge','danger')):
        nm=str(getattr(f,'modern',None) or getattr(f,'name',''))
        if nm in seen or c.danger_under(f.position,0.0,9.0,0.9,0.5,dangers=[f]) is None: continue
        hit=None
        for b in range(0,180,15):
            a,z=destination(f.position,b,650.0),destination(f.position,(b+180)%360,650.0)
            if clear(a) and clear(z): hit=(a,z); break
        if not hit: continue
        seen.add(nm); a,z=hit; print(f'== {port}: {nm}',flush=True); t=open(K_+'/road.yaml').read().replace('NATION','britain')
        t=''.join(l for l in t.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:'))
        t=t.replace('{lat_deg: 50.4120, lon_deg: -3.4985}',f'{{lat_deg: {z.lat_deg:.6f}, lon_deg: {z.lon_deg:.6f}}}').replace('{lat_deg: 50.4100, lon_deg: -3.4950}',f'{{lat_deg: {a.lat_deg:.6f}, lon_deg: {a.lon_deg:.6f}}}').replace('{lat_deg: 50.4120, lon_deg: -3.4915}',f'{{lat_deg: {destination(a,b,300.0).lat_deg:.6f}, lon_deg: {destination(a,b,300.0).lon_deg:.6f}}}').replace('ports: [torbay, plymouth, dartmouth]',f'ports: [{port}]').replace('bound for Torbay','bound for '+name_)
        x=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); x.write(t); x.close()
        try: sf=load_scenario(x.name); w=make_scenario_world(sf); begin(w,sf)
        except Exception as e: print('   no scene:',str(e)[:200]); break
        finally: os.unlink(x.name)
        w.run(5); say(w,'let go the best bower'); w.run(240); ship=w.own; say(w,'go to the launch'); boat=w.own; say(w,'give way'); say(w,'pull for the Juno'); near=9e9
        for k in range(50):
            w.run(30); near=min(near,bearing_and_distance(boat.position,f.position)[1])
            if boat.id not in w.hulls or any(e.kind in('boat.mark','boat.alongside_ship','ship.foundered') for e in boat.log): break
        w.run(300); print(f'   the launch in the world {boat.id in w.hulls}, nearest the rock {near:.0f} m, aground {boat.ship.extra.get("aground")}'); [print('     ',e.tick,e.kind,e.text[:260]) for e in boat.log if e.kind in('boat.mark','ship.foundered','ship.leak','boat.stove') or 'aground' in e.kind or 'Rocks' in e.text or 'strikes' in e.text]
        done+=1; break
    if done>=N: break
print('ended well')
