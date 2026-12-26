# ruff: noqa
"""Each of two saves by the replay alone: is what it gives its own game, up to the leaving? And how long the asking takes. python prefix.py"""
from names import *
import time
d=Path(tempfile.mkdtemp()); a,b=game("fill away",3000),game("beat to quarters",3000)
for w in(a,b):
    p=leaves(w,d); p.with_suffix(".checkpoint").unlink(); g,r=replay.load_report(p,ship_factory); x,y=[e.to_dict() for e in w.log],[e.to_dict() for e in g.log]
    print(p.name,r.how,"the beginning of its own log:",x[:len(y)]==y,"wanting at the end:",[e["text"][:50] for e in x[len(y):]])
t=time.time(); replay.own_save_path(b,d); print("asked with both there: %.2f s"%(time.time()-t),"lines",len(b.log))
