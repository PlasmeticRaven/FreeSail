from lib import *
# the privateer xebec's chase of me in a calm: what course she steers and what she is told
kn_=float(sys.argv[1]); s=sys.argv[2]; en=sys.argv[3]; nat=sys.argv[4]; hr=int(sys.argv[5])
o=destination(Position(49.5,-5.4),float(sys.argv[6]) if len(sys.argv)>6 else 90,3*1852)
w=sea(s,at=(49.5,-5.4),hour=hr,kn=kn_,frm=270,ships=[ship(en,'Renard',nat,(o.lat_deg,o.lon_deg),'cruise for prizes off the Lizard within 40 miles')]); w.submit('set plain sail'); v=w.vessels.find('Renard')
for k in range(16):
    w.run(600); b,d=bearing_and_distance(v.position,w.position); h=v.crew
    if h: print(f'  {w.clock.tick//60}m range {round(d/1852,2)} we bear {round(b)} from her; her head {round(math.degrees(h.ship.dyn.heading))%360} kn {kn(h)} {h.captain.state} {sw(h)}')
log(v.crew,0,'[Cc]ourse|[Ss]teer|full and by|chase|sweep|box|near the wind',n=230)
