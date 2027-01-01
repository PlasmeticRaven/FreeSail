import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
from freesail.core import replay
D=sys.argv[1]
for n,sc,t in (("first300","../../data/scenarios/first-action",280),("ff","ff",400),("fa","fa",400),("fd","fd",200)):
    w=F.begin(sc); w.run(t); print(n,[i["words"][:110] for i in w.readings["strangers"]["items"]],"hulls",[h.ship.name for h in w.hulls.values()]); replay.save_to_file(w,f"{D}/{n}.json")
