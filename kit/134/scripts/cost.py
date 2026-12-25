import sys,os,time; sys.path.insert(0,os.getcwd())
from tests.test_captains import _in_the_iroise,_hope_off_the_lizard
import freesail.world.captains as C
for name,(w,v),port in (("Iroise",_in_the_iroise()[:2],"Roscoff"),("Lizard",_hope_off_the_lizard(),"Dartmouth")):
    v.brain.set_intent(f"bound for {port}")
    if not v.brain.planned: v.brain._plan()
    pl=C.Planner(w); here=v.position; wd=v._wind_at(w)[0]
    t=time.perf_counter(); n=20
    for _ in range(n): v.brain._off_and_on(pl)
    a=(time.perf_counter()-t)/n
    t=time.perf_counter()
    for _ in range(2000): v.brain._hold_the_offing()
    b=(time.perf_counter()-t)/2000
    t=time.perf_counter(); v.brain._plan(); c=time.perf_counter()-t
    print(name,"choose a place ms",round(a*1000,1),"minute's reading us",round(b*1e6,1),"whole trial ms",round(c*1000,1))
