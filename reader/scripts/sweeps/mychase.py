from lib import *
# my own chase, in a calm, the sweeps pulling: every bearing
s=sys.argv[1]
for wind,frm in ((0,270),(2,270)):
  for brg in (0,90,180,270):
    o=destination(Position(49.5,-5.4),brg,3*1852)
    w=sea(s,at=(49.5,-5.4),hour=8,kn=wind,frm=frm,ships=[ship('merchant brig','Nancy','france',(o.lat_deg,o.lon_deg),'bound for Brest',goal='bound for Brest')],crewed={'cap':0}); v=w.vessels.find('Nancy'); w.submit('set plain sail'); w.run(300); w.submit('sweep her'); w.run(240)
    b,d=bearing_and_distance(w.position,v.position); e=w.submit('chase the sail'); w.run(300); print(s,'wind',wind,'from',frm,'| bears',round(b),round(d/1852,1),'| head 5 min on',round(math.degrees(w.ship.dyn.heading))%360,'|',e.text[:200]); sys.stdout.flush()
w.submit('steer 90'); 
for o in ('steer for the Lizard','shape a course for Falmouth','bear up','luff up','keep her away','full and by','tack','wear ship','steady','helm a-starboard'): q(w,o,n=250); w.run(60)
