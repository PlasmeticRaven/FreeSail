"""Reads and prints: a fog of a cable pinned; every way of following or commanding another hull. K = this folder."""
import sys; K=sys.argv[1]; exec(open(K+'/where.py').read())
from freesail.world import knowledge
FOG=dict(sky='thick',weather='fog',visibility='a cable')
def see(w,tag):
    far=sum(len(w.vessels.strangers_of(w,v,set())) for v in w.vessels.vessels if not v.done and v.crew is None) if hasattr(w,'vessels') else None
    H=[(h.id,'awake' if getattr(h,'awake',None) else 'asleep',getattr(h.conditions,'visibility',None),[round(s.distance_m/1852,1) for s in (h.lookout.sightings if h.lookout else []) if s.seen_as=='sail']) for h in w.hulls.values()]
    seas=w.sea_vessels; far=sum(len(seas.strangers_of(w,v,set())) for v in seas.vessels if not v.done and v.crew is None)
    print(f'{tag:42} t{w.clock.tick} followed {w.followed!s:16} weather {w.conditions.visibility}/{w.conditions.weather} | '+'; '.join(f'{a}:{b}:{c} sees{d}' for a,b,c,d in H)+f' | far captains see {far}')
def say(w,x): e=w.submit(x); print('  >',x,'->',e.kind,e.text[:140]); return e
which=sys.argv[2]
if which=='consort':
    w=game(K+'/../sight/busy-sea.yaml',sky=FOG,start='1805-06-12T10:00'); w.run(60); see(w,'aboard'); say(w,'heave to'); w.run(840); see(w,'hove to')
    for who in ('Sparrow','Nancy','Renard','the ship'):
        try: print('  follow',who,w.follow(who).text)
        except ValueError as e: print('  follow',who,'REFUSED',str(e)[:100]); continue
        w.run(180); see(w,'following '+who)
    say(w,'go to the boat'); w.run(120); see(w,'in the boat'); print('  follow the ship',w.follow('the ship').text); w.run(120); see(w,'in the boat, his ship followed'); say(w,'come aboard'); w.run(900); see(w,'aboard once more')
    print('  sky lines:',[(e.tick,e.text[:110]) for h in [w.first_hull] for e in h.log if e.kind.startswith('weather')])
elif which=='command':
    w=game(K+'/../sight/busy-sea.yaml',sky=FOG,start='1805-06-12T10:00',ships=[],squadrons=[],position=dict(lat_deg=50.1650,lon_deg=-5.0420),orders=['let go the best bower'],heading=0) ; w.run(300)
    for o in ('ship: a merchant brig "Fly" of Britain at 50 09.9 N 5 02.3 W, bound for Falmouth, intent: bound for Falmouth','command: a new command for Captain Curtis: the merchant brig "Fly" at Falmouth'): print('  world:',w.world_order(o,source=knowledge.OWNER_SOURCE).text[:170]); w.run(60)
    see(w,'aboard'); say(w,'go to the boat'); w.run(60); see(w,'in the boat'); say(w,'come alongside the Fly')
    for k in range(40):
        w.run(60); me=knowledge.players_person(w)
        if str(me.hull)==str(w.sea_vessels.find('Fly').id): break
    see(w,'aboard the Fly'); say(w,'take command of her'); w.run(300); see(w,'in command of the Fly'); first=w.first_hull; w.run(600); see(w,'ten minutes on'); row(w,'in command')
elif which=='observed':
    d=yaml.safe_load(open('data/scenarios/the-channel-observed.yaml')); w=game('data/scenarios/the-channel-observed.yaml',weather=dict(systems=[dict(name='h',kind='high',radius_km=900,track=[dict(at='1805-06-01T00:00',x_km=300,y_km=-500,hpa=1024),dict(at='1805-08-30T00:00',x_km=300,y_km=-500,hpa=1024)])],background=dict(hpa=1015),sky=FOG)); w.run(120); see(w,'observed'); n=[v.name for v in w.sea_vessels.vessels if v.brain is not None][:1]
    if n: print('  follow',n,w.follow(n[0]).text); w.run(120); see(w,'following'); print(w.follow('nobody').text); w.run(120); see(w,'nobody')
