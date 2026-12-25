import sys,math,dataclasses; sys.path[:0]=[".","tests"]
exec(open(sys.argv[1]+"/flag3.py").read().split("for c in(18")[0])
for hh,m in ((23,1500.),(23,3000.),(12,1500.)):
    w=make_world=None
    from freesail.api.session import make_world
    w=make_world(SEED,"data/ships/cutter.yaml",dataclasses.replace(_action_scenario(),start_time=datetime(1805,6,12,hh,30)))
    v,e=_a_cutter_crewed(w,math.degrees(w.ship.heading)+90,m,nation="france"); e.submit("hoist the colours"); w.run(120); row(w,f"{hh}:30")
