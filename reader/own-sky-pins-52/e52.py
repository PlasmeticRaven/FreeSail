# e52.py DAY TICKS: the minutes about a line, her true place and the land between, her own cell and the eye's left out
import sys,os,math; S='SCRATCH'; day,T0=sys.argv[1],[int(x) for x in sys.argv[2].split(',')]; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
import tests.test_known_truths as T
from freesail.world import sight
from freesail.world.geo import Position,bearing_and_distance
from freesail.world.ships import _ground_and_tide
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
K=sight.HORIZON_NM_PER_ROOT_METRE
def land(w,here,there,eye):
    g,tide=_ground_and_tide(w); L=g.layer; b,d=bearing_and_distance(here,there); n=max(2,int(d/20)); D=d/1852; best=-99; wh=None
    cell=lambda p:tuple(math.floor(x+.5) for x in L.global_index(p.lat_deg,p.lon_deg)); ends={cell(here),cell(there)}
    for k in range(1,n):
        f=k/n; p=Position(here.lat_deg+f*(there.lat_deg-here.lat_deg),here.lon_deg+f*(there.lon_deg-here.lon_deg)); c=cell(p)
        if c in ends: continue
        h=float(L.value(*c) or 0)-tide
        if h<=0: continue
        x=f*D; z=eye+D*D/K**2+D*((h-eye)/x-x/K**2)
        if z>best: best=z; wh=(round(p.lat_deg,4),round(p.lon_deg,4),round(h),round(D-x,2))
    return round(best,1),wh
sf=load_scenario(T.GATE_5C_CRUISE if day=='cruise' else T.GATE_5C_MERCHANT); w=make_scenario_world(sf); begin(w,sf)
for t in T0:
    w.run(t-900-w.clock.tick)
    for _ in range(17):
        w.run(60)
        for v in w.vessels.vessels:
            if 'pilot-cutter' in v.id and v.position is not None:
                nm=bearing_and_distance(w.position,v.position)[1]/1852
                print(w.clock.tick,v.id,'%.2fnm'%nm,'%.4f,%.4f'%(v.position.lat_deg,v.position.lon_deg),'mast',round(v.height_m,1),'done',v.done,w.lookout.has_of(w,v),'hidden to',land(w,w.position,v.position,w.lookout.height_of_eye_m),'shut',v.id in str(w.lookout._shut_in))
    for e in w.log:
        if t-900<=e.tick<=t+120 and 'sail_lost' in e.kind: print('  LINE',e.tick,e.text)
    sys.stdout.flush()
