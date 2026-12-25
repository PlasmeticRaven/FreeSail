import sys, os; sys.path[:0]=[os.getcwd(), "/scratch"]
import find341 as F
from datetime import datetime
from freesail.core.world import Scenario
from freesail.world import ports as PO, captains as K
from tests.test_brains import FRIGATE, make_world
ids=sorted(PO.port_files())
w=make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0, position={"lat_deg":49.5,"lon_deg":-5.5}, region="atlantic-east", ports=ids, nation="britain"))
new=F._find
def place(x):
    try: return K._place_id(w,x)
    except ValueError: return "refused"
def both(x):
    out=[]
    for fn in (F.old,new):
        PO.Ports.find=fn; p=w.ports.find(x); out.append((p.id if p else "-", place(x)))
    return out
import re
ART=re.compile(r"^(the|le|la|les|el|il|lo|o|a|as|os|las|los|al|gli|i)\b[ -]|^l'",re.I)
for p in w.ports.ports.values():
    if ART.match(p.name) or ART.match(p.id):
        n=p.name; bare=ART.sub("",n) if ART.match(n) else None
        print(p.id,"|",n,"| name",both(n),"| id",both(p.id),"| id's words",both(p.id.replace("-"," ")),"| bare",bare,both(bare) if bare else "")
