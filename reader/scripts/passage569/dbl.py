from w import *
import yaml,glob
for f in sorted(glob.glob('data/ports/*.yaml')):
    p=Path(f).stem if 0 else os.path.basename(f)[:-5]
    try:
        sc=Scenario(chart='atlantic-east',ports=[p],position={'lat_deg':48.0,'lon_deg':-6.0}); w=make_world(7,'data/ships/frigate-36.yaml',sc); P=w.dealings.ports[p]; pl=C.Planner(w); L=[*pl._port_track(P,'from_sea'),*pl._port_track(P,'in')]
        B=[bearing_and_distance(a.position,b.position) for a,b in zip(L,L[1:])]; t=[(i,round(abs((B[i+1][0]-B[i][0]+180)%360-180)),L[i+1].words,round(B[i][1]/1852,1),round(B[i+1][1]/1852,1)) for i in range(len(B)-1)]
        t=[x for x in t if x[1]>=100 and x[3]>.3 and x[4]>.3]
        if t: print(p,P.nation if hasattr(P,'nation') else '',len(L),t,[(round(l.position.lat_deg,3),round(l.position.lon_deg,3)) for l in L[:3]])
    except Exception as e: print(p,type(e).__name__,str(e)[:80])
