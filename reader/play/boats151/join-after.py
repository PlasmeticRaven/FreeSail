"""After a tow is ended: is the boat at home in the record, and can she be used again. join-after.py K SHIP"""
import sys,os,tempfile; A=sys.argv[:]; K_=A[1]; exec(open(K_+'/scene.py').read())
t=open(K_+'/road.yaml').read().replace('NATION','britain').replace('data/ships/frigate-36.yaml',f'data/ships/{A[2]}.yaml').replace('from_deg: 320, knots: 14','from_deg: 320, knots: 1').replace('lat_deg: 50.4100, lon_deg: -3.4950','lat_deg: 50.4300, lon_deg: -3.4000'); t=''.join(l for l in t.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:')).replace('  - let go the best bower','  - steer north')
def sea():
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); f.write(t); f.close(); sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(f.name); w.run(300); return w

for end in ('the boat alongside','hoist in the boat','cut the boat adrift'):
    w=sea(); print('==',end); say(w,'tow her with the boat'); w.run(600); say(w,end)
    for k in range(3):
        d=w.players.dealings.boat; print('   ',w.clock.tick,d.boat_name,'away',d.away,'phase',d.phase,'hull',d.hull,'lost',d.lost,'same record' ); w.run(600)
    for o in ('the boat','tow her with the boat','the boat alongside','go to the boat'): say(w,o); w.run(300)
