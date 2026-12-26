# ruff: noqa
"""The scene of truth 7-908 g: who of the Sparrow's is hurt by the guns before the boarding, and by the fight after. python before.py"""
import sys; sys.argv=[sys.argv[0],"none"]
import fight as F, hashlib
from tests import test_boarding_checkpoint as T
w,m,s=T._scene(far=True); f=T.B.fight_of(m.ship); start=min((t for t,_s,_i,_n,k in F.HURT),default=0)
import freesail.combat.boarding as B
g=[x for x in F.HURT if x[1]=="Sparrow"]; board=next((e.tick for e in m.log if "board" in e.kind and "away" in e.text.lower()),None)
pre=[x for x in g if board is None or x[0]<board]; print("boarders away at",board,"| hurt before it",len(pre),"at",sorted({(t,sum(y[0]==t for y in pre)) for t,*_ in pre}),"killed",sum(x[4]=="killed" for x in pre)); print("   ids digest",hashlib.sha256(str([x[2] for x in pre]).encode()).hexdigest()[:10],"first",[x[3] for x in pre][:5])
w.run(600); print("   the fight",(f.round,f.over,f.lost_attack,f.lost_defence))
w,m,s=T._scene(far=True); f=T.B.fight_of(m.ship); from collections import Counter
print("   at the boarding, not fit of the Sparrow's:",sum(not q.fit for q in s.ship.extra["crew"].sailors),"told so far",len([x for x in F.HURT if x[1]=="Sparrow"]),"tick",w.clock.tick,[ (e.tick,e.text[:90]) for e in m.log if "board" in e.text.lower()][:3])
