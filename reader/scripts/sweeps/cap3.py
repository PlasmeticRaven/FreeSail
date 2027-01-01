from lib import *
w=sea('frigate-36',at=(50.06,-4.93),hour=10,kn=2,frm=200,ships=[ship('brig-sloop','Harpy','britain',(50.11,-5.03),'bound for Falmouth',goal='bound for Falmouth')],crewed={'cap':4,'range_nm':60}); v=w.vessels.find('Harpy'); w.run(900); h=v.crew; print(h.captain.state,sw(h))
with w.as_hull(h): print(h.submit('let go the anchor').text[:80]); print(h.submit('captain: carry on').text[:80])
for k in range(10): w.run(900); print('  ',(k+1)*15,'m',h.captain.state,sw(h),h.at_anchor,round(v.position.lat_deg,3),round(v.position.lon_deg,3))
log(h,0,'sweeps are|lay|avast pulling|anchored|[Ss]weeps laid|not wanted',n=200)
