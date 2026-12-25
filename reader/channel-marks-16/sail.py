# a schooner's captain out of a port from her berth, or into it from sea, with a figure put on the port in memory. Reads and prints only.
# sail.py out|in PORT DEST FIGURE|- WIND HOUR [SEED] [START_M: metres from the berth, bearing]
import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import captains as C, chart as CH; from freesail.world.ports import load_port,port_files
from freesail.world.geo import bearing_and_distance as BD,destination as D
a=sys.argv; way,k,dest,fig,wind,hour=a[1],a[2],a[3],None if a[4]=='-' else float(a[4]),float(a[5]),int(a[6]); seed=int(a[7]) if len(a)>7 else 7
c0=CH.load_chart('atlantic-east'); p0=load_port(port_files()[k],c0); berth=p0.anchorage.position; road=p0.outer_road.position
go=way=='go'
if go: way='out'
if way=='out': at=berth if len(a)<10 else D(berth,float(a[9]),float(a[8])); hd=wind
if go:
    m=[C._mark(type('W',(),{'chart':c0})(),str(x)) for x in p0.tracks['to_sea']]; m=[x[1] for x in m if x and BD(berth,x[1])[1]>150][0]; hd=BD(berth,m)[0]
else:
    m=C._mark(type('W',(),{'chart':c0})(),str(p0.tracks['from_sea'][0]))[1]; b=BD(road,m)[0] if BD(road,m)[1]>200 else BD(berth,road)[0]; at=D(road,b,min(3500.0,max(BD(road,m)[1],3000.0))); hd=(b+180)%360
w=make_world(seed,'data/ships/topsail-schooner.yaml',Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=12.0,gustiness=0.0,variability=0.0,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[k,dest],nation='denmark',ship_heading_deg=hd,**({} if way=='out' and not go else {'ship_speed_kn':4.0})))
P=w.dealings.ports[k]
if fig: P.track_notes={x:{'reached_nm':fig} for x in('in','to_sea')}
if go:
    pass
elif way=='out': w.run(10); w.submit('let go the best bower'); w.run(300)
name=w.dealings.ports[dest if way=='out' else k].name; w.captain.set_intent('bound for '+name)
if go:
    w.run(1); K=w.captain; K.legs=C.Planner(w)._port_track(P,'to_sea'); K.leg_i=0; K._plan_from=w.position; K._reload_leg_book(); K._shape_leg()
c=w.chart; dr=w.ship.hull.spec.draught_m; T=f'{os.path.basename(os.getcwd())} {a[1]} {k} {fig or "-"} w{wind:.0f} s{seed}'; n=len(list(w.log)); least=(99,); near={}; tr=[]; weighed=None; out='ran out of time'
haz=[f for f in c.nearby(berth,9*1852.0,CH._HAZARD_SEARCH_KINDS) if f.is_hazard]
for s in range(int(5*3600/20)):
    w.run(20); q=w.position; tr.append(q); d=c.depth_at(q); u=(d if d is not None else 99)+w.tide_height_m-dr
    if u<least[0]: least=(round(u,1),round(w.clock.tick/60),round(q.lat_deg,4),round(q.lon_deg,4),round(d,1))
    for f in haz:
        m=BD(q,f.position)[1]
        if m<near.get(f.id,(9e9,))[0]: near[f.id]=(m,w.clock.tick//60)
    L=list(w.log)
    for e in L[n:]:
        if e.kind=='ship.under_way' and weighed is None: weighed=e.tick//60
        if (e.kind in('ship.aground','captain.state','ship.anchored','port.pilot_aboard') or e.text.startswith('Shaped a course')) and '-v' in sys.argv: print('   ',e.tick//60,e.kind,'|',e.text[:210])
    n=len(L)
    if w.ground.aground: out='AGROUND'; break
    if way=='out' and w.captain.leg_i>=len(w.captain.legs or [1]) : out='out'; break
    if not os.environ.get('ON') and way=='out' and BD(berth,q)[1]>BD(berth,road)[1]+1852 and BD(road,q)[1]>1.2*1852 and BD(berth,q)[1]>2.5*1852: out='clear of the port'; break
    if way=='in' and w.at_anchor and s>30 and BD(q,berth)[1]<1852: out='at anchor %.0f m from the anchorage'%BD(q,berth)[1]; break
    if go and w.at_anchor and s>30: out='ANCHORED %.0f m from the berth'%BD(q,berth)[1]; break
    if way=='out' and w.at_anchor and weighed is not None and w.clock.tick/60>weighed+10: out='ANCHORED AGAIN %.0f m from the berth'%BD(q,berth)[1]; break
N=sorted((round(v[0]),i,v[1]) for i,v in near.items() if v[0]<450)[:3]
print('##',T,'|',out,'at minute',w.clock.tick//60,'under way',weighed,'| least under her',least,'| dangers (m, name, minute)',N,'| %.1f nm from the berth'%(BD(w.position,berth)[1]/1852),'| leg',getattr(w.captain,'leg_i',None),'of',len(w.captain.legs or []),flush=True)
