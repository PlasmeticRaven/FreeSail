import sys,time,pathlib
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.ui.server import Driver
from freesail.core.world import World
from freesail.core import replay as R
sf=load_scenario(pathlib.Path("data/scenarios/lugger-roscoff.yaml")); w=make_scenario_world(sf); begin(w,sf); d=Driver(w,compression=10.0)
real=World._tick_chart; on=[True]
def bad(self):
    if on[0] and self.clock.tick>=30: raise RuntimeError("made fault")
    return real(self)
World._tick_chart=bad
import threading; threading.excepthook=lambda a: None
d.go(); d.start(); time.sleep(5)
import json,hashlib
out=pathlib.Path(sys.argv[1])/"half.json"
out.write_text(json.dumps(w.save(),default=str)); R.write_checkpoint(w,out.with_suffix(".ckpt")); print("tick at the fault",w.clock.tick,"; save and checkpoint written with no word of it")
print("an order in the dead game:",d.submit("set the topsails" ).kind, "journal",len(w.journal))
on[0]=False
from freesail.api.session import *  # factory
import freesail.api.session as Se
fac=getattr(Se,"ship_factory",None) or getattr(Se,"make_ship",None)
try:
    _,w2=R.read_checkpoint(out.with_suffix(".ckpt")); print("checkpoint loads at",w2.clock.tick)
    [w2.tick() for _ in range(200)]
    r=make_scenario_world(sf); begin(r,sf); [r.tick() for _ in range(230)]
    print("goes on from part of a tick; the same as a whole game:",w2.position==r.position,w2.log.digest()==r.log.digest(),w2.rng.stream_names()==r.rng.stream_names(), float(w2.sea.sea_period_s)==float(r.sea.sea_period_s) if w2.sea else None)
    import io
    P=lambda x:(x.sea.reading() if x.sea else None, x.tide_height_m, len(x.log)); print(P(w2),P(r))
except Exception as ex: print("load:",type(ex).__name__,ex)
