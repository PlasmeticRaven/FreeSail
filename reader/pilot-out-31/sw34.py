"""sw34.py TREE OUT PORTS(comma|all) [NAME=factor ...]  -- each port, a fair wind and one abeam, and the same given at her anchor"""
import sys, os, json, time, math, re
tree, out, ports = sys.argv[1:4]
S='SCRATCH'; R=f'{S}/{tree}'; os.chdir(R); sys.path.insert(0,R)
from datetime import datetime
from freesail.world import dealings as D, ports as P
for a in sys.argv[4:]:
    if '=' in a:
        k,v=a.split('='); 
        if hasattr(D,k): setattr(D,k,getattr(D,k)*float(v)); print(k,getattr(D,k))
from tests.test_ports import world_at, _pilot_aboard, events
from freesail.world.geo import bearing_and_distance
from freesail import units
import yaml,glob
ways=[a[5:] for a in sys.argv if a.startswith('ways:')] or ['under']
ways=ways[0].split('+')
winds=[a[6:] for a in sys.argv if a.startswith('winds:')]
kn=float(([a[3:] for a in sys.argv if a.startswith('kn:')] or ['12'])[0])
hour=int(([a[2:] for a in sys.argv if a.startswith('h:')] or ['9'])[0])
ids=[os.path.basename(f)[:-5] for f in sorted(glob.glob('data/ports/*.yaml'))] if ports=='all' else ports.split(',')
res={}; CH=None
probe=world_at({"lat_deg":50.16,"lon_deg":-5.03},chart='atlantic-east',ports=None) if False else None
def game(pid,wind,way,keep=None):
    import freesail.world.ports as PP
    raw=yaml.safe_load(open(f'data/ports/{pid}.yaml'))
    from tests.test_ports import world_at
    w=None
    from freesail.world.ports import load_port
    global CH
    CH=CH or world_at({'lat_deg':50.0,'lon_deg':-6.0},chart='atlantic-east').chart
    port=load_port(f'data/ports/{pid}.yaml',CH)
    a=port.anchorage.position; r=port.outer_road.position
    brg=bearing_and_distance(a,r)[0]
    frm=(brg+180)%360 if wind=='fair' else (brg+90)%360 if wind=='beam' else float(wind)
    w=world_at({"lat_deg":a.lat_deg,"lon_deg":a.lon_deg},heading=frm,wind=frm,wind_kn=kn,start=datetime(1805,6,12,hour,0),chart='atlantic-east',ports=[pid],ship=SHIP.get(pid,FRIG))
    return w,port
from tests.test_ports import FRIGATE as FRIG
SHIP={}
def ship_for(pid,port,w):
    d=w.chart.depth_at(port.anchorage.position)
    return d
for pid in ids:
    for wind in (winds or ['fair','beam']):
        for way in ways:
            t0=time.time()
            try:
                w,port=game(pid,wind,way)
                d=ship_for(pid,port,w)
                if d is not None and d<6.5 and pid not in SHIP:
                    SHIP[pid]=SCH=__import__('glob').glob('data/ships/topsail-schooner*')[0]; w,port=game(pid,wind,way)
                w.run(60); w.submit('let go the best bower'); w.run(300)
                r={'ship':SHIP.get(pid,'frigate')}
                if not w.at_anchor: r['end']='never at anchor'; res[f'{pid}|{wind}|{way}']=r; continue
                if way=='under':
                    w.submit('get under way')
                    for _ in range(90):
                        w.run(30)
                        if events(w,'ship.aground'): break
                        if not w.at_anchor and not any(i.evo.id in('weigh','get_under_way','weigh_anchor') for i in w.ship.extra['evolutions'].instances): break
                if events(w,'ship.aground'): r['end']='lost before'; res[f'{pid}|{wind}|{way}']=r; continue
                _pilot_aboard(w,pid); t=w.clock.tick; n=len(w.log)
                r['given']=w.submit('let the pilot take her out').text[:160]
                end=None
                for m in range(1,181):
                    w.run(60)
                    if events(w,'ship.aground'): end=f'aground {m}'; break
                    if not w.dealings.conn:
                        txt=' / '.join(e.text for e in list(w.log)[n:] if e.kind.startswith('port.'))
                        if 'pilot_left' in [e.kind for e in list(w.log)[n:]] or 'yours, sir' in txt or 'yours, sir' in txt:
                            end=f'out {m}'; break
                if end is None: end='waits' if w.at_anchor else 'under way'
                r['end']=end; p=w.position; r['pos']=[round(p.lat_deg,4),round(p.lon_deg,4)]
                r['say']=[(e.tick-t,e.text[:170]) for e in list(w.log)[n:] if 'pilot' in str(e.actor) or e.kind.startswith('port.') or 'aground' in e.kind][-60:]
            except Exception as x:
                import traceback; r={'end':'ERR '+repr(x)[:200],'tb':traceback.format_exc()[-600:]}
            r['s']=round(time.time()-t0,1); res[f'{pid}|{wind}|{way}']=r
            print(pid,wind,way,r['end'],r['s'],flush=True); json.dump(res,open(f'{S}/{out}','w'))
