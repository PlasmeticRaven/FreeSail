import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import fight as F; from g565 import say; from freesail.api import sail_keys as K
for sc,t in (("fa",360),("fd",200),("ff",360)):
    w=F.begin(sc); w.run(t); print("==",sc,F.truth(w))
    for v in F.sails(w):
        print("  ",v.name,K._calls(w,v)[:12])
