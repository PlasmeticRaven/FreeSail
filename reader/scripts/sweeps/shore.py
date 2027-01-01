from lib import *
s,hour,lat,lon,crs,how=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],sys.argv[6]
w=sea(s,at=(lat,lon),hour=hour,kn=float(sys.argv[7]) if len(sys.argv)>7 else 0.0); w.submit('set plain sail'); w.run(600); p0=w.position
if how=='with': w.submit('sweep her'); w.submit(f'steer {crs}')
if how=='after': w.submit('sweep her'); w.run(240); w.submit(f'steer {crs}')
g=None; w.run(14400)
g=[(e.tick,e.text[:110]) for e in w.log if e.kind=='ship.aground'][:1]; b,d=bearing_and_distance(p0,w.position)
print(s,hour,lat,lon,crs,how,'aground',g,'made',round(d/1852,2),round(b))
