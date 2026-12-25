import pathlib,json,threading,time,types,sys
# picture inside a tick: how long the World's lock is held
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.ui.server import Driver
from freesail.ui.painter import Painter
sf=load_scenario(pathlib.Path("data/scenarios/lugger-roscoff.yaml")); w=make_scenario_world(sf); begin(w,sf); w.run(61)
class C:
    def wants_chart(s,k): return False
    def draw(s,r,wait): time.sleep(1.2); return "x"   # section 1's measured picture, first after start 1.75 to 2.52 s
    def close(s): pass
for gl in(False,True):
    p=Painter(C(),gl=gl); seat=types.SimpleNamespace(hull=None,station="captain",hull_id="",afloat=False)
    for i in range(2):
        t=time.time(); r=p.paint_for(w,seat,"ship","","x",""); print("gl",gl,"ask",i,"%.2fs under the caller's lock, of which 1.2 the stand-in's drawing"%(time.time()-t),r)
