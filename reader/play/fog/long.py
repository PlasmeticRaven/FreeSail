"""where.py's table for a ship some hours out, her captain gone down into his boat and back; an argument: how many hours."""
import sys; exec(open(sys.argv[1]+'/where.py').read())
d=dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=140,cold_deg=300),track=[dict(at='1805-06-10T00:00',x_km=-250,y_km=350,hpa=1001),dict(at='1805-06-18T00:00',x_km=250,y_km=350,hpa=1001)])],climatology=False,background=dict(hpa=1015,gradient_hpa_per_100km=0.6,high_toward_deg=180))
w=game(sys.argv[1]+'/../sight/busy-sea.yaml',weather=d,start='1805-06-12T06:00',ships=[],squadrons=[]); w.submit('steer '+(sys.argv[3] if len(sys.argv)>3 else 'east')); w.run(int(float(sys.argv[2])*3600)); row(w,'out'); w.submit('heave to'); w.run(1200); print(w.submit('go to the boat').text[:150]); w.run(120); row(w,'in the boat'); print(w.submit('go aboard').text[:80]); w.run(600); row(w,'back')
print([ (e.tick,e.text) for e in w.log if e.kind.startswith('weather')][-6:])

w.run(3600) if 0 else None
