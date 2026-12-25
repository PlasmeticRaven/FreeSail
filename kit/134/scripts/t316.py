import sys, os; sys.path.insert(0, os.getcwd())
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import crews as K
from freesail import units
import tests.test_crews as T
from tests.test_brains import put
def go(start, before, asleep, after):
    w = make_world(7,"data/ships/frigate-36.yaml",Scenario(start_time=start,wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={"lat_deg":49.5,"lon_deg":-5.5},region="channel-west",nation="britain"))
    w.submit("set plain sail"); w.submit("heave to")
    b=put(w,"merchant brig","britain","49 33 N 5 30 W","bound for Falmouth","bound for Falmouth")
    w.run(before); nav=b.crew.navigation; p0=b.position
    say=lambda k: print(k, w.clock.ship_time.strftime("%d %H:%M"), b.crew.shape, "reading", nav.since_noon_reading(), nav.no_noon_words()[-40:], "kept", round(nav.reckoning.run_since_noon_nm,2))
    say("before"); K.demote(w,b); b.position=w.position.advanced(0.0,9.0*units.NAUTICAL_MILE); p1=b.position; w.run(60); say("a minute asleep"); w.run(asleep); say("asleep"); p2=b.position
    print("moved asleep nm", T.nm_between(p1,p2)); K.promote(w,b); say("waked"); w.run(60); say("a minute awake"); w.run(after); say("later")
    print([ (e.tick, e.text[:200]) for e in b.crew.log if e.kind=="reckoning.noon"])
go(datetime(1805,6,12,10,30),1800,3*3600,60)
print()
go(datetime(1805,6,12,11,0),2*3600+90,3*3600,600)
