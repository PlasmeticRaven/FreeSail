import os,sys; sys.path[:0]=[os.getcwd()]
from tests.test_crews import _forenoon,_slept,K,units
w,b=_forenoon(minute=25); crew=b.crew
before=crew.navigation.run_now_nm()
made=_slept(w,b,3*3600)
w.run(120)
print('run',before,made,crew.clock.ship_time)
for e in crew.log:
    if 'noon' in e.text.lower() or e.kind.startswith('crew.'): print(e.tick,e.ship_time if hasattr(e,'ship_time') else '',e.kind,e.text)
print(crew.navigation.run_now_nm(), crew.navigation.reckoning.noons)
