# every port's track in: from where the rule strikes each mark off, what lies under the line on, beside the track's own leg
import sys,os,glob,math,json; S='SCRATCH'; os.chdir(S+'/bm'); sys.path.insert(0,os.getcwd())
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import captains as C
from freesail.world.geo import bearing_and_distance,destination
from types import SimpleNamespace
ids=sorted(os.path.basename(f)[:-5] for f in glob.glob('data/ports/*.yaml'))
base=make_world(7,'data/ships/frigate-36.yaml',Scenario(chart='atlantic-east',ports=ids,position={'lat_deg':48.0,'lon_deg':-6.0})); ch=base.chart; cap=base.captain; pl=C.Planner(base); D=4.6
n=0; struck=0; bad=[]; held=0
for pid in ids:
    p=base.dealings.ports[pid]
    try: legs=[*pl._port_track(p,'from_sea'),*pl._port_track(p,'in')]
    except Exception as e: print(pid,e); continue
    for i in range(1,len(legs)-1):
        m,b,a=legs[i],legs[i+1],legs[i-1]
        if m.kind!='to' or not m.port: continue
        al,L=bearing_and_distance(a.position,m.position)
        for d in (1.95,1.6,1.3,1.0,.8,.6,.4) if m.reached_nm>1 else (.38,.25):
            dist=d*1852
            if dist>L+1: continue
            for off in (-.3,0,.3) if m.reached_nm>1 else (-.1,0,.1):
                here=destination(destination(m.position,al+180,dist),al+90,off*1852); n+=1
                if (ch.depth_at(here) or -9)<D+1: continue
                fake=SimpleNamespace(world=SimpleNamespace(chart=ch,navigation=SimpleNamespace(account_now=lambda h=here:h)),_berth_figures=lambda:SimpleNamespace(draught_m=D))
                ok=C.Captain._line_on_serves(fake,m,b)
                if not ok: held+=1; continue
                struck+=1
                mine=ch.least_depth_along(here,b.position); its=ch.least_depth_along(m.position,b.position)
                fm={f.id:(o) for f,o,_ in ch.line_passes(here,b.position,units.CABLE)}; fi={f.id:o for f,o,_ in ch.line_passes(m.position,b.position,units.CABLE)}
                hd=lambda f: ch.feature(f).head_above_datum_m()
                new=[(f,round(o),hd(f)) for f,o in fm.items() if (f not in fi or o<fi[f]-20) and (hd(f) is None or hd(f)>-D)]
                if new or (mine and mine[0]<D): bad.append((pid,m.words,b.words,d,off,'least',mine and round(mine[0],1),'own',its and round(its[0],1),'new or nearer dangers',new,'own dangers',[(f,round(o)) for f,o in fi.items()]))
print(len(ids),'ports; places',n,'struck off',struck,'held',held,'of the struck: with a danger nearer, or less than she draws',len(bad))
seen=set()
for b in bad:
    if (b[0],b[1]) in seen: continue
    seen.add((b[0],b[1])); print(b)
