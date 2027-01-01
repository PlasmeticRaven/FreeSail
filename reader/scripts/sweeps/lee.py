from lib import *
# a ship becalmed near the land with the stream: left alone, and at her sweeps
ship_,fit,hour,lat,lon,crs,mode=sys.argv[1],sys.argv[2] or None,int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6],sys.argv[7]
w=sea(ship_,at=(lat,lon),hour=hour,kn=0.0,fit=fit); w.submit('set plain sail'); w.run(600)
if mode!='none': q(w,*mode.split('|'),n=260); q(w,f'steer {crs}',n=200)
def near(w):
    try: return [w.submit(x).text[:150] for x in ('the depth',)]
    except Exception as e: return str(e)
p0=w.position
for k in range(12):
    w.run(1200); p=w.position; b,d=bearing_and_distance(p0,p)
    if k%3==2: print(f'   {(k+1)*20} min: kn {kn(w)} sweeps {sw(w)} from start {round(d/1852,2)} nm to {round(b)}; aground', bool(getattr(w,"aground",None) or w.ship.extra.get("aground")))
log(w,600,'ground|struck|touch|sweep|relieve|danger|rock|shoal')
