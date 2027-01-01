"""V57: a player's game of an hour, a boat away and a consort followed, under the climatology's weather: written down to the figure. player.py OUT"""
import sys, json
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
w=make_world(11,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,6,14,10,0),position={"lat_deg":50.160,"lon_deg":-5.034},region="channel-west",ports=["falmouth"],nation="britain",climatology=True))
w.world_order('ship: a brig-sloop "Harpy" of Britain at 50 04 N 5 01 W, bound for Falmouth, intent: bound for Falmouth','the owner')
w.world_order('ship: a cutter "Bb" of Britain at 48 40 N 6 10 W, bound for Falmouth, intent: bound for Falmouth','the owner')
out=[]
def note():
    o=w.own; c=w.conditions; out.append([w.clock.tick,o.ship.name,o.position.lat_deg,o.position.lon_deg,w.wind.direction_from,w.wind.speed,c.sky,c.weather,c.visibility,c.pressure_hpa,w.ship_x_km,w.ship_y_km]+[[v.name,v.position.lat_deg,v.position.lon_deg,getattr(v,"speed_kn",0)] for v in w.vessels.vessels])
def run(n):
    for _ in range(n//60): w.run(60); note()
said=[]
for o,n in (("let go the best bower",600),("go to the boat",60),("out oars",0),("give way",0),("steer west",600),("come alongside",300)): said.append(w.submit(o).text); run(n)
for f in ("Harpy","Bb","the ship"):
    said.append(str(w.follow(f).text)); run(300)
logs=[[e.tick,e.kind,e.text] for e in w.log.all()]; hers={v.name:[[e.tick,e.kind,e.text] for e in v.crew.log.all()] for v in w.vessels.vessels if v.crew is not None}
json.dump([out,said,logs,hers],open(sys.argv[1],"w"),default=str); print(len(out),"minutes",len(logs),"lines",{k:len(v) for k,v in hers.items()},"systems",len(w.systems.systems) if w.systems else None,"fault",w.fault); print([s[:70] for s in said])
