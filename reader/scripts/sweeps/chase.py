from lib import *
# a chase in a calm: an enemy with sweeps and one without; told to who sees her
s,en,rng,wind=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); nat=sys.argv[5] if len(sys.argv)>5 else 'france'
o=destination(Position(49.5,-5.4),90,rng*1852)
w=sea(s,at=(49.5,-5.4),hour=8,kn=wind,frm=270,ships=[ship(en,'Renard',nat,(o.lat_deg,o.lon_deg),'cruise for prizes off the Lizard within 40 miles')]); w.submit('set plain sail'); v=w.vessels.find('Renard')
me=sys.argv[6] if len(sys.argv)>6 else 'sit'; w.run(120)
if me=='sweep': q(w,'sweep her',n=100); w.run(240); q(w,'chase the Renard','steer for the sail','keep her ahead',n=200)
for k in range(16):
    w.run(900); b,d=bearing_and_distance(w.position,v.position); h=v.crew; es=sw(h) if h else None
    print(f'  {w.clock.tick//60}m range {round(d/1852,2)} brg {round(b)} her kn {round(getattr(v,"speed_kn",0),1)} crew {bool(h)} {getattr(getattr(h,"captain",None),"state",None) or v.state if hasattr(v,"state") else ""} at_sweeps {v.at_sweeps} {es} guns {getattr(getattr(h.ship.extra.get("quarters"),"at_quarters",None),"real",None) if h else None} | we {kn(w)} {sw(w)}')
log(w,0,'sweep',n=230); q(w,'the sail','where is the Renard','describe the sail',n=300)
if v.crew: print('   HER LOG'); log(v.crew,0,'sweep|becalm|ground|quarters',n=200)
