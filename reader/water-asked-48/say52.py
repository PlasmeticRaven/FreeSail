# say52.py: a plain order in many roads and winds: what she is told, beside water sounded by me every 20 m off the chart, its dangers in; then what it names carried out to the letter
import sys,os,math,re; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail import units
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import bearing_and_distance,destination
import freesail.evolutions.scripts as SC
ch=load_chart('atlantic-east'); ship=sys.argv[1]; ports=sys.argv[2].split(','); hr=int(sys.argv[3]); sail=len(sys.argv)>4
def mine(w,deg):
    wants=1.5*w.ship.hull.spec.draught_m; t=w.tide_height_m; p=w.position; why=''
    D=[f for f in ch.dangers_about(p,7000.)]
    for k in range(1,279):
        q=destination(p,deg,20.*k); d=ch.depth_at(q)
        if d is not None and d+t<wants: return 20*k/1852,'%.1f m'%(d+t)
        for f in D:
            h=f.head_above_datum_m()
            if bearing_and_distance(q,f.position)[1]<=max(f.extent_m,0) and (h is None or t-h<wants): return 20*k/1852,f.id+('?' if h is None else '')
    return 3.0,''
def make(port,wd):
    at=load_port(port_files()[port],ch).anchorage.position
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,hr,0),wind_from_deg=float(wd),wind_speed_kn=12.,gustiness=0.,variability=0.,position={"lat_deg":at.lat_deg,"lon_deg":at.lon_deg},chart='atlantic-east',ports=[port]))
    w.run(60); w.submit('let go the best bower'); w.run(300); return w
for port in ports:
    for wd in range(0,360,45):
        try: w=make(port,wd)
        except Exception as e: print(port,wd,'ERR',repr(e)[:80]); continue
        if w.ground.aground: print(port,wd,'aground at her berth'); continue
        n=len(w.log); w.submit('get under way'); w.run(5); told=[e.text for e in list(w.log)[n:] if 'she has water for' in e.text]
        by=math.degrees(SC.close_hauled_true_angle(w.ship)+.5*units.POINT); m={t:mine(w,wd-s*by) for t,s in SC.CASTS}; its={t:round(SC._clear_run_nm(w,math.radians(wd-s*by)),1) for t,s in SC.CASTS}
        nm=re.search(r"steer (\w+)'",told[0]) if told else None; extra=''
        if nm:
            i=next(i for i in range(32) if units.point_name(math.radians(11.25*i))==nm[1]) if ' ' not in nm[1] else None; v=mine(w,11.25*i); extra=f'NAMED {nm[1]} mine {v[0]:.2f} {v[1]}'
        elif told and re.search(r"steer ([^']+)'",told[0]):
            nm=re.search(r"steer ([^']+)'",told[0]); i=next(i for i in range(32) if units.point_name(math.radians(11.25*i))==nm[1]); v=mine(w,11.25*i); extra=f'NAMED {nm[1]} mine {v[0]:.2f} {v[1]}'
        out=''
        if nm and sail:
            a=w.submit('belay that'); b=w.submit(f'get under way and steer {nm[1]}'); k0=len(w.log); end='?'
            for k in range(80):
                w.run(60)
                if w.ground.aground: end='ASHORE'; break
            else: end='clear' if not w.at_anchor else 'AT ANCHOR'
            uw=[e.text[:60] for e in w.log if e.kind=='ship.under_way']; st=[e.text[-75:] for e in w.log if e.kind=='ship.under_way']
            out=f'| belay: {a.text[:70]} | {b.kind} {b.text[:60]} | {end} {st}'
        print(port,wd,'its',its,'mine',{t:(round(x[0],2),x[1]) for t,x in m.items()},'| told',told and told[0][29:140],extra,out,flush=True)
