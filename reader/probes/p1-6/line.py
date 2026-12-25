import sys,re; sys.path[:0]=[".","tests"]
import pathlib
from freesail.api.viewer_coast import _files_why
from freesail.world.chart import load_chart
from freesail.world.chart import ChartError
ch=load_chart("channel-west"); n=0; bad=[]; names=set()
roots=["/opt/Free Sail/data/charts/heights","C:\\Users\\A Name\\Free Sail\\data\\charts\\heights","\\\\host\\share\\x\\heights","D:/games/heights","C:\\2\\1s\\9_9\\heights","C:\\a.b\\old.npz.d\\heights"]
for h in ch.heights:
    for t,p in h.paths.items():
        for r in roots:
            sep="\\" if "\\" in r else "/"
            for w in ("the heights tile %s is listed in the manifest and is not on the disk","the heights tile %s cannot be read: 12 bytes, where the manifest records 900","the heights tile %s cannot be read: [Errno 13] Permission denied: '%s'"):
                P=sep.join([r,pathlib.Path(p).parent.name,pathlib.Path(p).name]); m=w.replace("%s",P); m2=w.replace("'%s'",repr(P)).replace("%s",P)
                for q in (m,m2):
                    n+=1; s=_files_why(ChartError(q)); names.add(s)
                    if h.key not in s.split("layer ")[1].split()[0] or s.split("layer ")[1].split()[0]!=pathlib.Path(p).parent.name: bad.append((q,s))
print(n,"messages; wrong or telling:",len(bad),bad[:2],"\nall the words said:",sorted(names))
for q in ("the heights tile C:\\x.npz\\heights\\2\\7_7.npz is damaged","the heights tile 7_7.npz","the heights tile C:\\my heights\\7_7.npz"): print("contrived:",q,"->",_files_why(ChartError(q)))
# the window's pattern: what it takes out
from tests import test_window_and_never_a_hand as W
got={}
real=W.re.sub
def spy(p,r,v,*a):
    for m in re.finditer(r"0x[0-9a-fA-F]+",v): got.setdefault((v[max(0,m.start()-4):m.start()],v[m.end():m.end()+1],len(m.group())),0); got[(v[max(0,m.start()-4):m.start()],v[m.end():m.end()+1],len(m.group()))]+=1
    return real(p,r,v,*a)
W.re=type("R",(),{"sub":staticmethod(spy)})
w,_=W._sailed("encounter",True); st=W._state(w); print("notes",len(st["notes"]),"; addresses taken out (before, after, length):",got)
