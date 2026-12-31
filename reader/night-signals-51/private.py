# ruff: noqa
"""The private signal by night from a friend and an enemy with a guess, at half a mile (a sail) and a mile and a half (a light): what our log says, and what `answer` does. python private.py (cwd a tree)"""
from night import sea, lines
for nat in ("britain","france"):
    for m in (0.5,1.5):
        w,v,c=sea(m,nation=nat,name="Didon",kind="frigate"); w.submit("hoist the stern lantern"); c.submit("hoist the stern lantern"); w.run(60); n=len(w.log); nc=len(c.log); print("==",nat,m,c.submit("make the private signal").text[:120]); w.run(240); print("   we answer:",w.submit("answer the private signal").text[:140]); w.run(300)
        print(*["     ours: "+str(x) for x in lines(w.log,n)],sep="\n"); print(*["     hers: "+str(x) for x in lines(c.log,nc)],sep="\n"); print("   recognised",getattr(w.captain,"recognised",None))
        if nat=="britain": n=len(w.log); print("   ours made:",w.submit("make the private signal").text[:110]); w.run(400); print(*["     ours: "+str(x) for x in lines(w.log,n)],sep="\n")
