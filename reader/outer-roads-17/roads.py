# the sixteen roads: the mark, the port file's place, the water, the anchoring circle, the nearest dangers and marks, the tracks and tide words
import sys,os,yaml,math; sys.path.insert(0,os.getcwd())
from types import SimpleNamespace as N
from freesail.world.chart import load_chart; from freesail.world import chart as CH,captains as C,regimes as R; from freesail.world.ports import load_port,port_files
from freesail.world.tide import load_tide; from freesail.world.geo import bearing_and_distance as BD,destination as D
c=load_chart('atlantic-east'); t=load_tide(); pf=port_files(); w=N(chart=c)
S16='algiers almeria cartagena ceuta gibraltar ivica malaga morlaix oran palma st-helier st-marys syracuse tangier tarifa trapani'.split()
for k in (sys.argv[1:] or S16):
    p=load_port(pf[k],c); y=yaml.safe_load(open(pf[k])); o=p.outer_road; q=o.position; f=c.features.get(o.feature_id) if o.feature_id else None
    lo,hi=R.tide_span(t,q); ring=min((c.depth_at(D(q,b,m)) or 0) for b in range(0,360,15) for m in(100,200,300))
    hz=sorted((round(BD(q,h.position)[1]),h.id) for h in c.nearby(q,2500.0,CH._HAZARD_SEARCH_KINDS) if h.is_hazard)[:2]
    nr=sorted((round(BD(q,g.position)[1]),g.id,round(BD(g.position,q)[0])) for g in c.features.values() if g.id!=o.feature_id and BD(q,g.position)[1]<6000)[:3]
    print(f"{k}: '{o.name}' [{o.feature_id}] {q.lat_deg:.4f} {q.lon_deg:.4f} mark apart {round(BD(q,f.position)[1]) if f else None} m | file depth {o.depth_m and round(o.depth_m/1.8288,1)} fm bottom {getattr(o,'bottom',None)} | water {c.depth_at(q):.1f} m = {c.depth_at(q)/1.8288:.0f} fm, least within 300 m {ring:.1f}, tide {lo:.1f}..{hi:.1f} | road to anchorage {BD(q,p.anchorage.position)[1]/1852:.2f} nm | dangers {hz} | near (m, id, bearing FROM it) {nr}")
    print('    tide file',y.get('tide'),'| tracks',{a:[str(x) for x in b] for a,b in (y.get('tracks') or {}).items()}); print('    track legs read',{a:[C._mark(w,str(x)) is not None for x in b] for a,b in (p.tracks or {}).items()},'pilot station',(y.get('pilot') or {}).get('station'))
    print('    notes:',[l.strip()[:230] for l in open(pf[k]) if 'outer road' in l.lower() or 'outer_road' in l][:4])
