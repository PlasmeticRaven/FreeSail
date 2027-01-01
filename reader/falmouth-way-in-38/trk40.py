# every leg of every port's track by the dangers, worked by my own sampling every 10 m
import sys,os,glob,math; S='SCRATCH'; os.chdir(S+'/pk'); sys.path.insert(0,os.getcwd())
from freesail import units
from freesail.world.geo import Position,bearing_and_distance,destination
import tests.test_ports as TP
w=TP._track_world(); ch=w.chart; ports=w.ports.ports if hasattr(w.ports,'ports') else w.dealings.ports
files={os.path.basename(f)[:-5] for f in glob.glob('data/ports/*.yaml')}; print('ports asked',len(ports),'of files',len(files),'missing',files-set(ports))
F=[f for f in ch.features.values() if f.is_hazard] if hasattr(ch,'features') and not callable(ch.features) else []
import collections; print('features of danger kind',len(F),collections.Counter(getattr(f,'kind','') for f in F).most_common(12))
bad=set(); none=[]; n=0; close=[]
byd=lambda p:[f for f in F if abs(f.position.lat_deg-p.lat_deg)<.3 and abs(f.position.lon_deg-p.lon_deg)<.45]
for pid,port in sorted(ports.items()):
    if not any(port.tracks.values()): none.append(pid)
    for which in port.tracks:
        for a,b in TP._track_legs(port,which):
            n+=1; brg,d=bearing_and_distance(a,b); k=max(1,int(d/10)); R=6371000.0; la=math.radians((a.lat_deg+b.lat_deg)/2)
            ax,ay=0,0; bx=math.radians(b.lon_deg-a.lon_deg)*R*math.cos(la); by=math.radians(b.lat_deg-a.lat_deg)*R; L=math.hypot(bx,by) or 1
            for f in F:
                if abs(f.position.lat_deg-a.lat_deg)>1.5: continue
                fx=math.radians(f.position.lon_deg-a.lon_deg)*R*math.cos(la); fy=math.radians(f.position.lat_deg-a.lat_deg)*R
                t=max(0,min(1,(fx*bx+fy*by)/L/L)); off=math.hypot(fx-t*bx,fy-t*by)
                if off<f.extent_m: bad.add((pid,which,f.id,round(off),round(f.extent_m),getattr(f,'kind',''),f.head_above_datum_m(),f.depth_fathoms))
                elif off<max(f.extent_m,0)+50: close.append((pid,which,f.id,round(off),round(f.extent_m),f.head_above_datum_m(),f.depth_fathoms))
print('legs',n,'ports with no track',len(none)); held=TP._TRACKS_THROUGH_A_DANGER
print('through, mine',len({x[:3] for x in bad}),'held',len(held)); print('mine and not held:'); [print('  ',x) for x in sorted(bad) if x[:3] not in held]; print('held and not mine',held-{x[:3] for x in bad}); print('held:'); [print('  ',x) for x in sorted(bad) if x[:3] in held]
print('within sixty metres of a danger\'s edge',len(close)); [print('  ',x) for x in sorted(close)]
p=ports['falmouth']; rock=ch.feature('black-rock-falmouth'); legs=TP._track_legs(p,'in')
def least(a,b,f):
    g,d=bearing_and_distance(a,b); return round(min(bearing_and_distance(destination(a,g,d*k/600),f.position)[1] for k in range(601)))
for a,b in legs: print('leg',a,b,'least',ch.least_depth_along(a,b)[0],{f.id:least(a,b,f) for f in F if least(a,b,f)<800} if 1 else '')
m=legs[0][1]; A=legs[0][0]; B=legs[1][1]; g,d=bearing_and_distance(A,m)
for short in (740,370,0,-370): 
    h=destination(m,g+180,short) if short>=0 else destination(m,g,-short); print('mark struck off',short,'m short: the line on to Carrick Road passes the rock at',least(h,B,rock),'m; least water',round(ch.least_depth_along(h,B)[0],1))
Z=[f for f in F if not f.extent_m]; print('hazards with no extent',len(Z)); T=set()
for pid,port in sorted(ports.items()):
    for which in port.tracks:
        for a,b in TP._track_legs(port,which):
            R=6371000.0; la=math.radians((a.lat_deg+b.lat_deg)/2); bx=math.radians(b.lon_deg-a.lon_deg)*R*math.cos(la); by=math.radians(b.lat_deg-a.lat_deg)*R; L=math.hypot(bx,by) or 1
            for f in F:
                if abs(f.position.lat_deg-a.lat_deg)>1.5: continue
                fx=math.radians(f.position.lon_deg-a.lon_deg)*R*math.cos(la); fy=math.radians(f.position.lat_deg-a.lat_deg)*R; t=max(0,min(1,(fx*bx+fy*by)/L/L)); off=math.hypot(fx-t*bx,fy-t*by)
                if f.extent_m<=off<185: T.add((pid,which,f.id,round(off),f.extent_m,f.head_above_datum_m()))
print('CABLE'); [print('   c',x) for x in sorted(T)]
