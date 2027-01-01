"""Reads and prints: a game begun in the rain; ten hours on, in clear weather, a brig four miles off; the captain goes down into the boat and comes back. What the ship's own lookout has."""
import sys; K=sys.argv[1]; exec(open(K+'/where.py').read())
from freesail.world import knowledge
from freesail.world.geo import destination,format_position
d=dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=120,cold_deg=250),track=[dict(at='1805-06-10T00:00',x_km=0,y_km=100,hpa=1003),dict(at='1805-06-18T00:00',x_km=0,y_km=100,hpa=1003)])],climatology=False,background=dict(hpa=1015,gradient_hpa_per_100km=0.6,high_toward_deg=180))
w=game(K+'/../sight/busy-sea.yaml',weather=d,start='1805-06-12T03:30',ships=[],squadrons=[]); ship=w.own; row(w,'the start'); w.submit('steer east')
def sails(h): return [(s.feature.name,round(s.distance_m/1852,1)) for s in h.lookout.sightings if s.seen_as=='sail']
w.run(int(float(sys.argv[2])*3600)); p=destination(w.position,90.,4*1852.)
print(w.world_order(f'ship: a merchant brig "Betsey" of Britain at {p.lat_deg:.4f} N {-p.lon_deg:.4f} W, bound for Falmouth, intent: bound for Falmouth',source=knowledge.OWNER_SOURCE).text[:110]); w.submit('heave to'); w.run(1200); row(w,'there'); print('   SHIP LOOKOUT',sails(ship)); n=len(ship.log)
print(w.follow('Betsey').text); m=len(w.log)
for k in range(4): w.run(300); print('   ',w.clock.tick,'the ship lookout has',sails(ship),'| the boat',sails(w.own),'| Betsey sees',[s['id'] for s in w.vessels.strangers_of(w,w.vessels.find('Betsey'),set())])
row(w,'twenty minutes following the Betsey'); print('   HER LOG:',[(e.tick,e.text[:130]) for e in list(ship.log)[n:] if e.kind.startswith(('lookout','weather'))]); print('   THE BOAT:',[(e.tick,e.text[:130]) for e in w.log if e.kind.startswith(('lookout','weather'))][-8:])
print(w.follow('the ship').text); q=len(ship.log); w.run(900); row(w,'back'); print('   SHIP LOOKOUT',sails(ship)); print('   HER LOG:',[(e.tick,e.text[:130]) for e in list(ship.log)[q:] if e.kind.startswith(('lookout','weather'))])
