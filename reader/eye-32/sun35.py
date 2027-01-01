import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
src=open(S+'/eye35.py').read().split("R={}")[0]; exec(src)
for p in (None,'40 N 15 W','49 42 N 0 10 E'):
    w=world(); w.run(600)
    if p: w.look_at(p)
    m=[v for v in w.vessels.vessels if v.id=='medusa'][0]; n=len(w.log); k=len(m.story or ())
    L=[]
    for i in range(12):
        w.run(300); L.append((w.daylight, round(m.position.lat_deg,3), round(m.position.lon_deg,3)))
    print(t,p,L); print('    ',list(m.story or ())[k:][:8])
