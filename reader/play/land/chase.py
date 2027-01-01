"""A French brig off the west of the Lizard runs round it to the eastward; the Amazon chases her from four miles to the westward. What the lookout says, what the captain may ask, and when she opens. chase.py K [hours]"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); H=float(sys.argv[2]) if len(sys.argv)>2 else 3
brig=dict(id='renard',description='merchant brig',name='Renard',nation='france',position=(sys.argv[3] if len(sys.argv)>3 else '49 56.6 N 5 12.5 W'),goal='bound for Falmouth',intent='bound for Falmouth',colours='shown')
w=game(sys.argv[4] if len(sys.argv)>4 else '49 58.0 N 5 16.0 W',heading=120,speed=5,ships=[brig],orders=['make sail']); L=Log(w); w.run(240); [print('   ',x) for x in L.new()]; say(w,'give chase'); last=None
asks=['the chase','what is in sight','the stranger','the lookout','give chase','stand by the stranger','hail her','show me the brig']
v=w.vessels.find('Renard')
if v is None: print('no Renard',[x.name for x in w.vessels.vessels]); v=w.vessels.vessels[0]
for k in range(int(H*60)):
    w.run(60); r=has(w,v); s=seen(w).get('renard')
    for x in L.new(): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (r,bool(s))!=last or k%20==0:
        print(f'{w.clock.ship_time:%H:%M} she is at {format_position(v.position)}, {nm(w.position,v.position):.1f} miles; we at {format_position(w.position)} steering {math.degrees(w.ship.heading):.0f}; rule: {r}; lookout has {s}')
        if last and r!=last[0]: [say(w,a) for a in asks]
        last=(r,bool(s))
