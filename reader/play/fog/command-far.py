"""Nine hours from the start the captain takes command of a brig, and sails on in her two hours; his first ship is left to her officer. Each hull's weather beside the weather where she is, and her log."""
import sys; K=sys.argv[1]; exec(open(K+'/where.py').read())
from freesail.world import knowledge; from freesail.world.geo import destination
d=dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=120,cold_deg=250),track=[dict(at='1805-06-10T00:00',x_km=0,y_km=100,hpa=1003),dict(at='1805-06-18T00:00',x_km=0,y_km=100,hpa=1003)])],climatology=False,background=dict(hpa=1015,gradient_hpa_per_100km=0.6,high_toward_deg=180))
# she begins sixty-odd kilometres south of Falmouth and sails up to it, for a command is given only where the ship lies at a port
w=game(K+'/../sight/busy-sea.yaml',weather=d,start='1805-06-12T03:30',ships=[],squadrons=[],position=dict(lat_deg=49.50,lon_deg=float(sys.argv[2]) if len(sys.argv)>2 else -5.08)); first=w.own; w.submit('steer north')
while w.position.lat_deg<50.12 and w.clock.tick<16*3600: w.run(300)
def W(o): e=w.world_order(o,source=knowledge.OWNER_SOURCE); print('  world:',e.text[:200]); w.run(30); return e
W('ship: a merchant brig "Fly" of Britain at 50 09.9 N 5 02.3 W, bound for Falmouth, intent: bound for Falmouth')
fly=w.sea_vessels.find('Fly'); w.submit('heave to'); w.run(1200); row(w,'hove to, the brig by')
W('command: a new command for Captain Curtis: the merchant brig "Fly" at Falmouth')
print(w.submit('go to the boat').text[:90]); print(w.submit('come alongside the Fly').text[:90]); me=knowledge.players_person(w)
for k in range(240):
    w.run(60)
    if k%60==59: w.submit('come alongside the Fly')  # the boat may touch on the ebb and lie
    if str(me.hull)==str(fly.id): break
print(w.clock.tick,'aboard',me.hull,'| last of the log',[(e.tick,e.kind,e.text[:170]) for e in list(w.log)[-9:]]); n=len(w.log); print(w.submit('take command of her').text[:160]); w.run(300); row(w,'in command'); 
start=first._position; at=first._geo_last  # a place on the sphere and on the plane, to check her far sailing by
for o in ('weigh anchor','make sail','steer south'): print('  >',w.submit(o).text[:140]); w.run(900)
for o in ('ship: Amazon intent: bound for Brest','ship: Amazon goal intent: bound for Brest','ship: Amazon goal: intent: bound for Brest','ship: Amazon, intent: bound for Brest'):
    if 'not carried out' not in W(o).text: break
for k in range(6):
    w.run(3600); row(w,f'{k+1} h on'); d=start.offset_to(first._position); print(f"   the first ship, from where he left her: by the sphere {d[0]/1000:.1f},{d[1]/1000:.1f}; on the plane {(first._geo_last[0]-at[0])/1000:.1f},{(first._geo_last[1]-at[1])/1000:.1f}")

print('HER LOG',[(e.tick,e.text[:150]) for e in list(w.log)[n:] if e.kind.startswith(('weather','wind'))][:12]); print('wind told',w.submit('the wind').text[:150],'|',w.submit('the glass').text[:150]); print('FIRST SHIP LOG',[(e.tick,e.text[:120]) for e in first.log if e.kind.startswith('weather') and e.tick>33000][:8])
