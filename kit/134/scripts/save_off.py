import sys,os,tempfile; sys.path.insert(0,os.getcwd())
from pathlib import Path
from tests.test_captains import _hope_off_the_lizard, _in_the_iroise
import freesail.world.captains as C
from freesail.core import replay as R
def go(w,v,port,name):
    v.brain.set_intent(f"bound for {port}"); w.run(3000)
    b={k:v.brain._business[k] for k in v.brain._business if "way" in k}
    print(name,"standing off",C.NO_WAY in v.brain._business,C.plain_position(v.position),b)
    p=Path(tempfile.mkdtemp())/"a.checkpoint"; R.write_checkpoint(w,p); h,x=R.read_checkpoint(p); y=x.sea_vessels.find("Hope")
    assert {k:y.brain._business[k] for k in b}==b and y.plan==v.plan and y.cycle==v.cycle
    for k in range(4):
        w.run(2700); x.run(2700)
        print("  ",w.clock.tick,v.position==y.position,C.plain_position(v.position),w.log.digest()==x.log.digest(),C.NO_WAY in y.brain._business,[q[2] for q in v.plan if len(q)>2][:2])
w,v=_hope_off_the_lizard(); go(w,v,"Dartmouth","Lizard")
w,v,_=_in_the_iroise(); go(w,v,"Roscoff","Iroise")
w,v,_=_in_the_iroise(48+24.7/60,-(5+2.7/60)); go(w,v,"Torbay","Ushant")
