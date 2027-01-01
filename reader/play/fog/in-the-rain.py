"""The rain comes over a ship, her boat, a consort ahead and a brig behind. When does each have it, when is each deck told, and what is seen of a ship in the rain from one that is not?"""
import sys; K=sys.argv[1]; exec(open(K+'/where.py').read())
d=dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=120,cold_deg=250),track=[dict(at='1805-06-10T00:00',x_km=0,y_km=100,hpa=1003),dict(at='1805-06-18T00:00',x_km=0,y_km=100,hpa=1003)])],climatology=False,background=dict(hpa=1015,gradient_hpa_per_100km=0.6,high_toward_deg=180))
boat='boat' in sys.argv; w=game(K+'/../sight/busy-sea.yaml',weather=d,start='1805-06-12T11:10',squadrons=[]); w.submit('heave to'); w.run(1200); ship=w.own
if boat: print(w.submit('go to the boat').text[:60],w.submit('pull to the south').text[:60])
had={}; there={}; seen=None
for k in range(70):
    w.run(60)
    for h in w.hulls.values():
        if h._position is None or h.conditions is None: continue
        t=w.systems.conditions_at(*own_plane(w,h),w.clock.ship_time).weather
        if t=='rain' and h.id not in there: there[h.id]=w.clock.tick
        if h.conditions.weather=='rain' and h.id not in had: had[h.id]=w.clock.tick
    now=[(s.feature.modern,round(s.distance_m/1852,1)) for s in ship.lookout.sightings if s.seen_as=='sail']; rain={h.id for h in w.hulls.values() if h.conditions and h.conditions.weather=='rain'}
    state=(tuple(a for a,_ in now),tuple(sorted(rain)))
    if state!=seen: seen=state; print(w.clock.tick,'in rain',sorted(rain),'| ship has',now,'| others see',{h.id:[s.feature.modern for s in h.lookout.sightings if s.seen_as=='sail'] for h in w.hulls.values() if h.lookout and h is not ship})
print('rain over her at',there); print('she has it at   ',had)
for h in w.hulls.values(): L=[(e.tick,e.text[:70]) for e in h.log if e.kind.startswith('weather') and e.tick>1200]; print('  deck',h.id,'told',L)
if boat:
    n=len(ship.log); print(w.submit('come aboard').text[:80]); w.run(3000); print('aboard',w.own is ship,'| HER LOG since',[(e.tick,e.text[:150]) for e in list(ship.log)[n:] if e.kind.startswith(('weather','boat.log','boat.hoist'))])
