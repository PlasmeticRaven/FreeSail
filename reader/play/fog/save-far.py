"""Saves made nine hours out in the systems' weather, aboard and in the boat. save-far.py K OUTDIR"""
import sys; K,O=sys.argv[1:3]; exec(open(K+'/where.py').read()); from freesail.core import replay
d=dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=120,cold_deg=250),track=[dict(at='1805-06-10T00:00',x_km=0,y_km=100,hpa=1003),dict(at='1805-06-18T00:00',x_km=0,y_km=100,hpa=1003)])],climatology=False,background=dict(hpa=1015,gradient_hpa_per_100km=0.6,high_toward_deg=180))
w=game(K+'/../sight/busy-sea.yaml',weather=d,start='1805-06-12T03:30',ships=[],squadrons=[]); w.submit('steer east'); w.run(9*3600); w.submit('heave to'); w.run(900)
replay.save_to_file(w,f'{O}/far-aboard.json'); print(w.submit('go to the boat').kind); w.run(300); row(w,'boat'); replay.save_to_file(w,f'{O}/far-boat.json')
