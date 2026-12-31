# ruff: noqa
"""The real server with a save that takes six seconds, and more signals than one. python slow.py <seconds between> <signal,signal,...> (cwd a tree)"""
import sys, signal, time, subprocess, threading, re
from pathlib import Path
import exit as X
gap=float(sys.argv[1]); sigs=[getattr(signal,s) for s in sys.argv[2].split(",")]
SLOW="import sys,time\nfrom freesail.core import replay\nold=replay.save_to_file\ndef slow(*a,**k):\n    time.sleep(6); return old(*a,**k)\nreplay.save_to_file=slow\nfrom freesail.ui import server\nsys.exit(server.main(sys.argv[1:]))\n"
class Slow(X.Game):
    def __init__(s): 
        real=subprocess.Popen
        def P(a,**k): return real([a[0],"-u","-c",SLOW,*a[4:]] if "freesail.ui.server" in a else a,**k)
        subprocess.Popen=P
        try: super().__init__()
        finally: subprocess.Popen=real
g=Slow(); s=X.Station(g,"officer"); print(g.order("you have the deck")[60:150]); i=X.hold(g,s); g.end(); t=s.text(i,10); print("told",t[:60]); s.call("journal",note="a note before a slow save") if len(sys.argv)<4 else None; j=s.go("stand_by",until="eight bells") if len(sys.argv)<4 else None
for x in sigs: time.sleep(gap); g.p.poll() is None and g.p.send_signal(x); print("   sent",x.name,round(time.time()-g.t0,1))
print("ended",g.gone(90),"status",g.p.returncode); print(*[x for x in g.said() if x[0]>=0],sep="\n   "); print("saves",[(p.name,"a note before a slow save" in p.read_text(),p.with_suffix(".checkpoint").exists()) for p in g.saves()],[p.name for p in (g.d/"saves").glob("*")] if (g.d/"saves").exists() else "")
