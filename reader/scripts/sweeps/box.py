from lib import *
ship_,fit,hour,lat,lon,crs,wind=sys.argv[1],sys.argv[2] or None,int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6],float(sys.argv[7])
w=sea(ship_,at=(lat,lon),hour=hour,kn=wind,fit=fit); w.submit('set plain sail'); w.run(600); q(w,'sweep her',f'steer {crs}'); p0=w.position
for k in range(int(sys.argv[8])):
    w.run(600); p=w.position; b,d=bearing_and_distance(p0,p); print(f'  {w.clock.tick}: kn {kn(w)} head {round(math.degrees(w.ship.dyn.heading))%360} ordered {getattr(getattr(w.ship,"helm",None),"order",None) or ""} {sw(w)} made {round(d/1852,2)} to {round(b)} set',[round(x,2) for x in w.ship.extra.get('water',(0,0))])
log(w,7000 if len(sys.argv)<10 else 600,'box|aback|helm|steer|course|ground|stand')
