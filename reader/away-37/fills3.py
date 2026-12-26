# ruff: noqa
"""Who gets her under way: the call as the wear is ordered. python fills3.py"""
import traceback
import tests.test_captain_away as A
w,x,h=A._his_ship_and_he_away("heave to"); w.scenario.crewed={"range_nm":200.0}; t0=w.clock.tick
w.run(int(13.5*3600))
s=x.ship; T=type(s); o=T.note; seen=[0]
def f(self,*a,**k):
    if "wear" in str(a)[:200] and not seen[0]:
        seen[0]=1; print(round((w.clock.tick-t0)/3600,3),a[:3]); print("".join(q.filename.split("freesail/")[-1]+":"+str(q.lineno)+" "+q.name+"\n" for q in traceback.extract_stack()[-32:-1][::-1]))
    return o(self,*a,**k)
T.note=f
w.run(400); print(seen)
