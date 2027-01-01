"""Reads and prints: an hour in the boat near the game's start while the systems' weather changes."""
import sys; K=sys.argv[1]; exec(open(K+'/where.py').read())
d=dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=120,cold_deg=250),track=[dict(at='1805-06-10T00:00',x_km=0,y_km=100,hpa=1003),dict(at='1805-06-18T00:00',x_km=0,y_km=100,hpa=1003)])],climatology=False,background=dict(hpa=1015,gradient_hpa_per_100km=0.6,high_toward_deg=180))
from datetime import datetime,timedelta; from freesail.world.weather import Weather
s=Weather(datetime(1805,6,12,4),None,seed=11,systems=d['systems'],background_hpa=1015,gradient=(.6,180.)); last=None; ch=[]
for k in range(0,16*60,5):
    t=datetime(1805,6,12,4)+timedelta(minutes=k); s.advance(t); c=s.conditions_at(0,0,t).visibility
    if last and c!=last: ch.append((t,last,c))
    last=c
print('changes at the start place',[(str(t),a,b) for t,a,b in ch]); t0=ch[0][0]-timedelta(minutes=50)
w=game(K+'/../sight/busy-sea.yaml',weather=d,start=t0.isoformat()[:16],squadrons=[]); w.submit('heave to'); w.run(1200); ship=w.own; row(w,'aboard'); print(w.submit('go to the boat').text[:60],'|',w.submit('pull to the south').text[:100])
for k in range(4): w.run(900); row(w,'boat'); print('   ship lookout',[(x.feature.name,round(x.distance_m/1852,1)) for x in ship.lookout.sightings if x.seen_as=='sail'])
print('   HER LOG',[(e.tick,e.text[:90]) for e in ship.log if e.kind.startswith(('weather','lookout.sail_lost'))][-8:]); n=len(ship.log); print(w.submit('come aboard').text[:80]); w.run(2700); row(w,'after'); print('   HER LOG',[(e.tick,e.text[:110]) for e in list(ship.log)[n:] if e.kind.startswith('weather')][:8])
