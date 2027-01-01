"""A boat named in an errand is the boat sent. join-errand.py K SHIP"""
import sys,os,tempfile; A=sys.argv[:]; K_=A[1]; exec(open(K_+'/scene.py').read())
t=open(K_+'/road.yaml').read().replace('NATION','britain').replace('data/ships/frigate-36.yaml',f'data/ships/{A[2]}.yaml'); t=''.join(l for l in t.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:'))
def sea():
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); f.write(t); f.close(); sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(f.name); w.run(300); return w
w0=sea(); B=[b.name for b in w0.ship.spec.boats]; print(A[2],B,[p.name+' '+str(p.role) for p in w0.people.people][:8]); off=[p.name for p in w0.people.people][1]
seen=set()
for b in ['the boat','a boat']+[x for x in B if not(x in seen or seen.add(x))]+['the cutter','the barge','the galley','the long-boat','the launch']:
    for e_ in (f'send {b} ashore',f'send {b} ashore with {off}',f'send {b} to the Juno with {off}',f'send {b} to the Juno with two hands',f'send {b} for water'):
        w=replay.trial_copy(w0,raising=True); n=w.clock.tick; say(w,e_); d=w.players.dealings.boat; w.run(120); print(f'        -> {d.boat_name!r} away {d.away} {d.phase}',[e.text[:140] for e in w.log if e.tick>=n and e.kind in('boat.stands','boat.away','boat.sent')][:2],flush=True)
# two at once
w=replay.trial_copy(w0,raising=True); [say(w,o) for o in (f'send {B[-1]} ashore',f'send {B[0]} to the Juno with {off}','the boat',f'go to {B[1 if len(B)>1 else 0]}')]; w.run(3600); say(w,'the boat'); print([e.text[:120] for e in w.log if e.kind.startswith('boat') and e.tick>300][-5:])
