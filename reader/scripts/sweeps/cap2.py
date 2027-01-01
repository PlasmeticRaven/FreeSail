from lib import *
w=sea('frigate-36',at=(50.06,-4.93),hour=8,kn=2,frm=180,ships=[ship('brig-sloop','Harpy','britain',(50.09,-5.0),'bound for Falmouth',goal='bound for Falmouth')],crewed={'cap':4,'range_nm':60}); v=w.vessels.find('Harpy')
for k in range(22): w.run(1800); h=v.crew; print('  ',(k+1)*30,'m',h.captain.state,(sw(h) or {}).get('st'),'head',round(math.degrees(h.ship.dyn.heading))%360,'kn',kn(h),h.at_anchor,round(v.position.lat_deg,3),round(v.position.lon_deg,3),'set',[round(x,2) for x in h.ship.extra.get('water',(0,0))]) if h else print(v.done)
log(v.crew,10000,'helm|[Ss]haped|anchor|ground|in sweeps|inin',n=330)
