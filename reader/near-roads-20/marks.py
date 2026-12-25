import sys,os,json,yaml; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import Position as Q,bearing_and_distance as BD,destination as D
import subprocess
c=load_chart('atlantic-east'); ks='boulogne cabras ceuta villefranche rosas lisbon bougie marsaxlokk scilla milazzo lampedusa lipari santa-cruz-de-la-palma rochefort'.split()
O={}
def old(k):
    t=yaml.safe_load(subprocess.check_output(['git','show',f'3f89f4e3:data/ports/{k}.yaml']))['anchorage']; return Q(t['lat_deg'],t['lon_deg'])
R={'lisbon':2200,'rochefort':2600,'rosas':2000,'milazzo':1800}
for k in ks:
    n=load_port(port_files()[k],c).anchorage.position; o=old(k); r=R.get(k,1200); st=r/60; g=[]
    for j in range(60,-61,-1):
        g.append([c.depth_at(n.advanced(i*st,j*st)) for i in range(-60,61)])
    sh={}
    for nm,p in(('old',o),('new',n)):
        a=[]
        for b in range(0,360,10):
            x=None
            for m in range(10,4000,10):
                d=c.depth_at(D(p,b,m))
                if d is None or d<=0: x=m;break
            a.append((b,x))
        z=[t for t in a if t[1]]; sh[nm]=(c.depth_at(p),min(z,key=lambda t:t[1]) if z else None,a)
    F=[(f.name,f.kind,f.position.lat_deg,f.position.lon_deg) for f in c.nearby(n,r*1.35)]
    O[k]=dict(st=st,g=g,old=(o.lat_deg,o.lon_deg),new=(n.lat_deg,n.lon_deg),F=F)
    print('##',k,'moved %.0f m toward %.0f'%(BD(o,n)[1],BD(o,n)[0]))
    for nm in sh: print('  ',nm,'%.1f m = %.1f fm; nearest dry %s'%(sh[nm][0],sh[nm][0]/1.8288,sh[nm][1]),'| dry by bearing',[(b,x) for b,x in sh[nm][2] if b%30==0])
    for f in c.nearby(n,r*1.35):
        if f.kind not in('bottom',): b,d=BD(n,f.position); b2,d2=BD(o,f.position); print(f'      {f.name} ({f.kind}): from new {b:.0f} {d:.0f} m; from old {b2:.0f} {d2:.0f} m')
json.dump(O,open('maps.json','w'))
