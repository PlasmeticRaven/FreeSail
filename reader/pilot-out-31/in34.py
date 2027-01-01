"""in34.py TREE OUT PORTS [bare] : taken in by the pilot from his station, wind abeam of the way in, and a fresh one fair; with `bare`, no sail set"""
import sys,os,json,time
tree,out,ports=sys.argv[1:4]; bare='bare' in sys.argv
S='SCRATCH'; os.chdir(f'{S}/{tree}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,_pilot_aboard,events
from freesail.world.geo import bearing_and_distance
from freesail.world.ports import load_port
CH=world_at({'lat_deg':50.0,'lon_deg':-6.0},chart='atlantic-east').chart; res={}
for pid in ports.split(','):
    port=load_port(f'data/ports/{pid}.yaml',CH); d=CH.depth_at(port.anchorage.position)
    ship='data/ships/topsail-schooner.yaml' if d is not None and d<6.5 else 'data/ships/frigate-36.yaml'
    a=port.outer_road.position if not bare else port.outer_road.position; brg=bearing_and_distance(a,port.anchorage.position)[0]
    for nm,frm in (('fair',(brg+180)%360),('beam',(brg+90)%360)):
        t0=time.time()
        try:
            from freesail.world.geo import destination
            p=a; 
            for k in range(1,7):
                q=destination(a,(brg+180)%360,k*600.0)
                if (CH.depth_at(q) or -1)>12: p=q
                else: break
            w=world_at({'lat_deg':p.lat_deg,'lon_deg':p.lon_deg},heading=brg,speed=0.0 if bare else 4.0,wind=frm,start=datetime(1805,6,12,9,0),chart='atlantic-east',ports=[pid],ship=ship)
            if not bare: w.submit('set plain sail'); w.run(240)
            _pilot_aboard(w,pid); t=w.clock.tick; n=len(w.log); g=w.submit('let the pilot take her in').text[:90]; end=None
            for m in range(1,181):
                w.run(60); L=list(w.log)[n:]
                if events(w,'ship.aground'): end=f'aground {m}';break
                if any(e.kind=='port.pilot_berth' for e in L): end=f'berth {m}';break
                if not w.dealings.conn: end=f'conn off {m}';break
            r={'end':end or ('waits' if w.at_anchor else 'under way'),'given':g,'say':[(e.tick-t,e.text[:170]) for e in L if 'pilot' in str(e.actor) or e.kind.startswith('port.') or 'aground' in e.kind][-40:]}
        except Exception as x: r={'end':'ERR '+repr(x)[:150]}
        res[f'{pid}|{nm}']=r; print(pid,nm,r['end'],round(time.time()-t0,1),flush=True); json.dump(res,open(f'{S}/{out}','w'))
