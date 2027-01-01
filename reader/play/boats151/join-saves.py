"""Saves of older trees (a prize with her crew aboard), opened by the tree under this, by three roads: has every boat her file, have the prize's crew their captor's books, and do the orders that want each of them work. join-saves.py K make|open DIR SHIP"""
import sys,os,tempfile,json,pathlib; A=sys.argv[:]; K_=A[1]; exec(open(K_+'/scene.py').read()); O=pathlib.Path(A[3]); O.mkdir(parents=True,exist_ok=True)
def gives(w,tag):
    p=w.players; j=w.hulls.get('juno'); from collections import Counter
    print('   ',tag,'tick',w.clock.tick,'| boats with no file:',[b.name for b in p.ship.spec.boats if not getattr(b,'file',None)],'| the Juno\'s:',[b.name for b in j.ship.spec.boats if not getattr(b,'file',None)] if j else None,'| men in the Juno by books:',dict(Counter(str(getattr(m,'books','') or 'NONE') for m in j.ship.extra['crew'].sailors)) if j else None,'prisoners',bool(j and j.ship.extra.get('prisoners')))
if A[2]=='make':
    for ship in A[4].split(','):
        t=open(K_+'/road.yaml').read().replace('NATION','france').replace('data/ships/frigate-36.yaml',f'data/ships/{ship}.yaml'); t=''.join(l for l in t.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:'))
        f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); f.write(t); f.close(); sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(f.name); w.run(600); W(w,'ship "Juno": a prize of the Amazon'); w.run(300); gives(w,'made '+ship); replay.save_and_say(w,O/f'{ship}-prize.json')
        say(w,'send the boat ashore'); w.run(200); replay.save_and_say(w,O/f'{ship}-prize-boat-away.json')
else:
    for f in sorted(O.glob('*.json')):
        for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try:
                if road=='checkpoint': w,r=replay.load_report(f,ship_factory); told=[str(x)[:230] for x in (getattr(r,'lines',None) or getattr(r,'gained',None) or [])]
                else: w=replay.replay(json.load(open(f)),ship_factory,road=road); told=''
            except Exception as z: print('==',f.stem,road,'REFUSED',type(z).__name__,str(z)[:300],flush=True); continue
            print('==',f.stem,road,told,flush=True); gives(w,'opened')
            for k in range(90):
                if not w.players.dealings.boat.away: break
                w.run(60)
            for o in ('the prize','send the boat to the Juno for three of our hands'): say(w,o)
            w.run(2400); gives(w,'after'); b=[x.name for x in w.players.ship.spec.boats]
            for o in (f'go to {b[-1]}',): say(w,o); w.run(60)
            say(w,'come alongside'); w.run(300); say(w,f'go to {b[0]}'); print('     hulls',list(w.hulls),flush=True)
