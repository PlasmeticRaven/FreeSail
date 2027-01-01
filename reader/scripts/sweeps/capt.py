from lib import *
# captains' ships becalmed near the land: aground or not, and how far along; trunk and here
n,m=int(sys.argv[1]),int(sys.argv[2]); J=[]
for (la,lo,port) in ((50.02,-5.045,'Plymouth'),(49.95,-5.16,'Plymouth'),(50.20,-4.20,'Falmouth'),(49.94,-5.25,'Falmouth')):
    for hr in (2,8):
        for frm in (90,270): J.append((la,lo,port,hr,frm))
for la,lo,port,hr,frm in J[n::m]:
    w=sea('frigate-36',at=(la-.12,lo+.05),hour=hr,kn=1.0,frm=frm,crewed={'cap':4,'range_nm':60.0},ships=[ship('brig-sloop','Harpy','britain',(la,lo),f'bound for {port}',goal=f'bound for {port}')]); v=w.vessels.find('Harpy'); p0=v.position; g=None; bx=0
    for k in range(12):
        w.run(1800); h=v.crew
        if h: g=g or next(((e.tick//60,e.text[:60]) for e in h.log if e.kind=='ship.aground'),None); bx=sum('box her off!' in e.text for e in h.log)
    b,d=bearing_and_distance(p0,v.position); print('RES',la,lo,port,'hour',hr,'wind 1 from',frm,'| aground',g,'| made',round(d/1852,1),round(b),'boxed',bx,h.captain.state if h else v.done); sys.stdout.flush()
