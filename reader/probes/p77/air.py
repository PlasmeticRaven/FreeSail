"""V77: every answer of World.air_of held beside one worked anew at that moment, through hours of moving weather, with orders and questions from outside between the seconds. From a tree's root."""
import sys; sys.path[:0]=["."]
from datetime import datetime
from freesail.core.world import World,_AIR
from freesail.core.sun import Sun
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
SK=set(); real=World.air_of; n=dict(asked=0,kept=0,bad=0,outkept=0)
def fresh(w,v):
    pos=v.position; pl=w.weather_plane(pos) if pos is not None else None
    if pl is None: f=w.hulls.get(w.followed) or w.players; return f.conditions,str(f.daylight)
    return (w.weather_of(None) if w.systems is None else w._sky_at(pl[0]/1e3,pl[1]/1e3)),str(Sun(pos.lat_deg).phase(w.clock.ship_time,pl[0]))
def air(self,v):
    t,k=_AIR.get(self,(-1,{})); hit=t==self.clock.tick and "_in_a_second" in self.__dict__ and v.id in k and k[v.id][0] is v.position
    a=real(self,v); n['asked']+=1; n['kept']+=hit
    SK.add((a[0].weather,a[0].visibility,a[1]))
    if a!=fresh(self,v): n['bad']+=1; n['bad']<4 and print('STALE',self.clock.tick,v.id,hit,a[0],fresh(self,v)[0])
    return a
World.air_of=air
for f,h in (('data/scenarios/tender.yaml',3),):
    sf=load_scenario(f); w=make_scenario_world(sf); begin(w,sf)
    for m in range(h*60):
        for v in list(w.vessels.vessels)[:6]: w.air_of(v)          # from outside
        if m%40==7: print(w.world_order('weather: low "n%d" radius 450 km at %s 50 50 985'%(m,w.clock.ship_time.strftime('%Y-%m-%dT%H:%M'))).text[:110])
        for v in list(w.vessels.vessels)[:6]: w.air_of(v)
        w.run(60)
    print(f,w.clock.ship_time,n,'ships',len(w.vessels.vessels),SK,flush=True)
