# a danger the sea makes for itself, the player asleep; a night in an ordinary passage: how often is a sleeper woken, and by what
import os,sys; mode,ship=sys.argv[1],sys.argv[2]; exec(open(os.environ['S']+'/r/lib.py').read())
def tail_(g,n):
    return [(str(e.ship_time)[11:16],e.kind,e.severity.value,one(e.text,120)) for e in list(g.w.log)[n:] if e.severity.value=='urgent' or e.kind in('report.called',)]
if mode=='shore':
    g=at_sea(ship,21,pos={"lat_deg":49.90,"lon_deg":-5.20},wind=14.0); g.T('steer north' if len(sys.argv)<4 else sys.argv[3]); 
    if 'cabin' in sys.argv: g.T('go below')
    g.run(3*3600//4,show='xx'); 
    from tests.test_people import _behind
    _behind(g.w,g.w.needs.take_in_hand(g.w.people.captain),awake=18); g.T('sleep'); 
    for i in range(24):
        n=len(g.w.log); a=g.w.people.captain; was=a.needs.asleep; g.run(300,show='xx'); u=tail_(g,n)
        if u or bool(a.needs.asleep)!=bool(was): print('  ',g.t(),'asleep' if a.needs.asleep else 'awake',a.where,u[:5])
        if was and not a.needs.asleep: g.W('woken'); g.T('wear ship'); break
else:
    from freesail.ui.server import prepare_game,server_parser
    sc={'plymouth':'merchant-schooner-plymouth','cruise':'naval-cruise','passage':'gate-5b-passage'}[ship]
    w=prepare_game(server_parser().parse_args(['--scenario',f'data/scenarios/{sc}.yaml']),say=lambda _:None); g=G(w)
    from tests.test_people import _behind
    t=0
    while g.w.clock.ship_time.hour!=22 and t<20*60: g.w.run(60); t+=1
    g.seen=[]; g.n=len(g.w.log); k=0
    for i in range(8*12):
        a=g.w.people.captain
        if not (a.needs and a.needs.asleep):
            _behind(g.w,g.w.needs.take_in_hand(a),awake=14); 
            if k<14: g.T('sleep'); k+=1
        n=len(g.w.log); g.run(300,show='xx'); 
        if not a.needs.asleep: print('   woken',g.t(),a.where,tail_(g,n)[:4])
    print('times put to bed',k)
