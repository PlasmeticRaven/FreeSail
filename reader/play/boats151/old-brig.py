"""A merchant brig's saves made on the trunk, where "the boat" was her long-boat, opened here, where it is her jolly boat: away across, ashore, with the kedge, towed astern, lost. old-brig.py K make|open DIR"""
import sys,json,pathlib; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); O=pathlib.Path(sys.argv[3]); O.mkdir(exist_ok=True,parents=True)
import tempfile,os
def brig():
    s=open(K_+'/road.yaml').read().replace('NATION','britain').replace('data/ships/frigate-36.yaml','data/ships/merchant-brig.yaml'); s=''.join(l for l in s.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:'))
    t=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); t.write(s); t.close(); sf=load_scenario(t.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(t.name); w.run(300); return w
def st(w): b=w.players.dealings.boat; return dict(name=b.boat_name,id=b.boat_id,away=b.away,lost=b.lost,phase=b.phase,towed=[x.name for x in w.ship.spec.boats if getattr(x,'towed',False)],tow=str({k:v for k,v in w.players.ship.extra.items() if 'boat' in k})[:200])
CASES={'across':(['send the boat to the Juno with the mate'],200),'ashore':(['send the boat ashore'],500),'kedge':(['lay out the kedge to the north'],200),'astern':(['veer the boat astern'],900),'hoisted-out':(['hoist out the long-boat'],900),'lost':(['veer the boat astern','cut the boat adrift'],900),'manned':(['go to the boat','give way','steer east'],200)}
if sys.argv[2]=='make':
    for n,(os_,k) in CASES.items():
        w=brig(); 
        for o in os_: say(w,o); w.run(k)
        replay.save_and_say(w,O/(n+'.json')); print('  ',n,st(w))
else:
    for n in CASES:
        f=O/(n+'.json')
        for road in ('checkpoint','transcript','acts'):
            try:
                if road=='checkpoint': w,r=replay.load_report(f,ship_factory); how=r.how
                else: w=replay.replay(json.loads(f.read_text()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
            except Exception as z: print('==',n,road,'REFUSED',type(z).__name__,str(z)[:300]); continue
            print('==',n,how,st(w)); t=w.clock.tick
            if road!='transcript': say(w,'the boat'); say(w,'come alongside' if n=='manned' else 'hoist in the boat' if n in('astern','hoisted-out') else 'the boat'); w.run(4500); print('    later',st(w),[(e.tick,e.text[:120]) for e in w.players.log if e.tick>t and ('boat' in e.text)][-4:])
