"""V57: in a player's game a ship 1,100 km off followed for two minutes: our own wind after. pf.py far|no"""
import sys, json
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
w=make_world(11,"data/ships/frigate-36.yaml",Scenario(start_time=datetime(1805,11,12,10,0),position={"lat_deg":49.7,"lon_deg":-5.2},region="channel-west",ports=["falmouth"],nation="britain",climatology=True))
w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 43 N 5 15 W, bound for Falmouth, intent: bound for Falmouth','the owner')
w.world_order('ship: a cutter "Bb" of Britain at 48 40 N 6 10 W, bound for Falmouth, intent: bound for Falmouth','the owner')
def wind():
    f=w.first_hull if hasattr(w,"first_hull") else w.hulls[list(w.hulls)[0]]; return f"{w.wind.direction_from*57.3:.0f} {w.wind.speed*1.944:.0f}kn, systems {len(w.systems.systems)}"
e=w.world_order('ship: a merchant brig "Far" of Britain at 45 00 N 19 00 W, bound for Falmouth, intent: bound for Falmouth','the owner'); print(e.text[:80])
w.run(600); o=[wind()]
if sys.argv[1]=="far": w.follow("Far"); w.run(120); w.follow("the ship")
for n in (60,3600,10800): w.run(n); o.append(wind())
print(sys.argv[1],o)
