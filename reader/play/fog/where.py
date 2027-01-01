"""Reads and prints: where on the weather's plane each hull is, and the weather read for her beside the weather where she truly is."""
import sys,yaml,tempfile,os; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
def game(path,**ch):
    d=yaml.safe_load(open(path)); 
    for k,v in ch.items():
        if k=='sky':
            if v is None: d['weather'].pop('sky',None)
            else: d['weather']['sky']=v
        elif k=='weather': d['weather']=v
        else: d[k]=v
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
def own_plane(w,h):
    """her place on the first hull's plane, by her position on the sphere"""
    o=w.first_hull; dx,dy=o._position.offset_to(h._position); return ((o._geo_last[0]+dx)/1000,(o._geo_last[1]+dy)/1000)
def row(w,tag=''):
    print(f'-- {tag} tick {w.clock.tick} followed {w.followed!r}')
    for h in w.hulls.values():
        if h._position is None: continue
        xy=(h.ship.x/1000 if not hasattr(h.ship,'dyn') else h.ship.dyn.x/1000, h.ship.y/1000 if not hasattr(h.ship,'dyn') else h.ship.dyn.y/1000)
        t=own_plane(w,h); c=h.conditions; s=w.systems.conditions_at(*t,w.clock.ship_time) if w.systems is not None else None
        print(f"   {h.id:22} awake {getattr(h,'awake',None)} her own x,y km ({xy[0]:.1f},{xy[1]:.1f}) truly ({t[0]:.1f},{t[1]:.1f}) | has: {c.sky}, {c.weather}, {c.visibility}, {c.pressure_hpa:.1f} hPa | there it is: {s.sky}, {s.weather}, {s.visibility}, {s.pressure_hpa:.1f} | wind {h.wind.base_speed*1.944:.1f} kn, there {w.systems.surface_wind_at(*t)[1]*1.944:.1f}")
