# d54.py TREE DAY: a pinned day sailed, its log kept whole and her track each five minutes
import sys,os,json; S='SCRATCH'; t,day=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import freesail.world.scenarios as SC
track=[]; o=SC.make_scenario_world
def mk(*a,**k):
    w=o(*a,**k)
    def f(e):
        if (not track or e.tick-track[-1][0]>=300) and w.position is not None: track.append((e.tick,round(w.position.lat_deg,4),round(w.position.lon_deg,4),round(w.ship.dyn.u*1.944,1)))
    w.log.subscribe(f); return w
SC.make_scenario_world=mk
if day.startswith('trial'):
    import tests.test_captain_trials as T; T.make_scenario_world=mk; w=T.trial(day)
else:
    import tests.test_known_truths as T
    if day=='merchant': r=T.the_scenario_whole(T.GATE_5C_MERCHANT,36,T.GATE_5C_MERCHANT_SAVE_TICK)
    elif day=='cruise': r=T.the_scenario_whole(T.GATE_5C_CRUISE,48,T.GATE_5C_CRUISE_SAVE_TICK)
    elif day=='intent': r=T.the_scenario_whole(T.GATE_6A_INTENT,36,T.GATE_6A_INTENT_SAVE_TICK)
    w=r[0] if isinstance(r,tuple) else r
json.dump(dict(digest=w.log.digest()[:16],log=[e.to_dict() for e in w.log],track=track),open(f'{S}/out54/{t}-{day}.json','w'),default=str); print(t,day,w.log.digest()[:16],len(w.log),'aground',sum(e.kind=='ship.aground' for e in w.log),flush=True)
