import os; src=open(os.environ['S']+'/h/v.py').read(); exec(src[:src.index("DOOR=[")])
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
def convoy():
    sf=load_scenario('data/scenarios/convoy.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(600)
    print('player',w.ship.name,[(v.name,v.id) for v in w.vessels.vessels][:10])
    for x in('make the convoy signal: make more sail','make the convoy signal: the ships astern to make more sail','make the signal to anchor'):
        ns={v.name:len(v.story) for v in w.vessels.active()}; P(w,x); w.run(1200)
        for v in w.vessels.active(): print('    ',v.name,[t[:120] for _,t in v.story[ns.get(v.name,0):]][:3])
def visitor_seat():
    "the player seated at a station aboard the Lynx's visit; seat goes with the person"
    from freesail.agents.seat import seat_player
    w,l=start(); s=seat_player(w,'officer of the watch',door='browser'); print('seat',s.station.name,s.station.person); p=next(p for p in w.people.people if p.name==s.station.person)
    M.put_aboard(w,p,l,'quarterdeck'); w.run(60); print('now',s.station.name,nm(w,w.followed) if hasattr(w,'followed') else '')
    for x in('where am i','weigh','standing order "w": every glass then weigh','draft a book "n": standing order "z": every glass then weigh','post the book "n"','make the signal to weigh','take in twenty tons of water','short allowance','hire a waterman','eat','sleep','go ashore'):
        try: e=s.route(x); print('  >',x,'->',e.kind,T(e,230))
        except Exception as ex: print('  >',x,'EXC',repr(ex)[:200])
    print('rules',[r.name for r in l.standing.book.rules],'Lynx people below',[ (q.name,q.where) for q in l.people.people if getattr(q.needs,'asleep','') if q.needs])
SC=dict(convoy=convoy,visitor_seat=visitor_seat)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=6)
