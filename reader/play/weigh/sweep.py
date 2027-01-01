"""Get under way from the roads, both tacks, eight winds, by a person's order and by a rule's: aground or not, and how. sweep.py SHIP HOUR KNOTS PORTS(comma) [minutes]. Each line: port wind tack who | outcome. Where the hands hold her, the order their line names is then given."""
import sys,math,re; sys.path.insert(0,'.'); from datetime import datetime; from functools import cache
from freesail.api.session import make_world; from freesail.core.world import Scenario; from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.geo import destination
import yaml,glob
REGIONS=['atlantic-east']; KN=1852/3600; ship,hour,knots,ports=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4].split(','); MIN=int(sys.argv[5]) if len(sys.argv)>5 else 35; LIE=int(sys.argv[6]) if len(sys.argv)>6 else 5
def region(port):
    for r in REGIONS:
        try: c=load_chart(r); at=load_port(port_files()[port],c).anchorage.position
        except Exception: continue
        try: d=c.depth_at(at)
        except Exception: d=None
        if d: return r,c
    raise SystemExit('no chart for '+port)
def out(c,at):
    """the bearing with the best water for three miles"""
    best=None
    for b in range(0,360,10):
        w=0
        for m in range(1,31):
            p=destination(at,float(b),m*185.2)
            try: d=c.depth_at(p)
            except Exception: d=None
            d=d if isinstance(d,(int,float)) else getattr(d,'depth_m',None) or getattr(d,'metres',None) or 0
            if d<7: break
            w=m
        if best is None or w>best[0]: best=(w,b)
    return best
def begin(port,wind):
    r,c=R[port]; at=load_port(port_files()[port],c).anchorage.position
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=wind,wind_speed_kn=knots,gustiness=0.0,variability=0.0,position=dict(lat_deg=at.lat_deg,lon_deg=at.lon_deg),chart=r,ports=[port])); w.run(60); w.submit('let go the best bower'); w.run(LIE*60); return w
def rel(w): return (math.degrees(w.wind.direction_from-w.ship.dyn.heading)+180)%360-180
def sail(w,order,actor,mins):
    w.submit(order,actor=actor) if actor else w.submit(order); held=''; x=y=None; ast=0; away=under=None; t0=w.clock.tick
    for k in range(mins*60+2400):
        w.tick(); 
        if away is None and 'is aweigh' in ' '.join(e.text for e in w.log if e.tick==w.clock.tick): away=w.clock.tick; x,y=w.ship_x,w.ship_y
        if away: ast=min(ast,w.ship.dyn.u/KN)
        if w.ground.aground or (away and w.clock.tick-away>mins*60): break
        if not away and any(e.kind=='evolution.failed' and e.tick==w.clock.tick for e in w.log): held=next(e.text for e in w.log if e.kind=='evolution.failed' and e.tick==w.clock.tick); break
    d=math.hypot(w.ship_x-x,w.ship_y-y) if x is not None else 0
    un=next((e.tick for e in w.log if e.kind=='ship.under_way' and e.tick>=t0),None); ab=sum(e.kind=='ship.aback' and e.tick>=t0 for e in w.log); drag=sum('drag' in e.text.lower() and e.tick>=t0 for e in w.log)
    return dict(aground=bool(w.ground.aground),away=away and away-t0,under=un and un-(away or un),m=round(d),astern=round(ast,1),aback=ab,drag=drag,kn=round(w.ship.dyn.u/KN,1),held=held)
R={p:region(p) for p in ports}
pts='N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW'.split()
for p in ports:
    at=load_port(port_files()[p],R[p][1]).anchorage.position; o=out(R[p][1],at); c=pts[round(o[1]/22.5)%16]; print(f'# {p} on {R[p][0]}: the clearest way out {c}, {o[0]/10:.1f} miles',flush=True)
    for wind in range(0,360,45):
        for tack in ('starboard','larboard','none'):
            order=f'get under way on the {tack} tack and steer {c}' if tack!='none' else f'get under way and steer {c}'
            w=begin(p,float(wind)); lies=rel(w); q=sail(w,order,None,MIN); s=f'{p} {wind} {tack} lies {lies:.0f}'
            fate='AGROUND' if q['aground'] else 'held' if q['held'] else 'out' if q['away'] else 'NOT AWAY'
            print(f"{s} | {fate} under {q['under']} m {q['m']} astern {q['astern']} aback {q['aback']} drag {q['drag']} kn {q['kn']}",flush=True)
            if q['held']:
                m=re.search(r"'(Get under way on the \w+ tack)'",q['held']); w.run(600); q2=sail(w,(m.group(1).lower() if m else 'get under way')+f' and steer {c}',None,MIN)
                print(f"   then as named | {'AGROUND' if q2['aground'] else 'out' if q2['away'] else 'NOT AWAY '+q2['held']} under {q2['under']} m {q2['m']} astern {q2['astern']} aback {q2['aback']} drag {q2['drag']} kn {q2['kn']}" + ('' if m else ' NO ORDER NAMED '+q['held']),flush=True)
