# ruff: noqa
"""What the game says of the empty station after the game is opened again (the state, the orders that stand, the page's snapshot), and after a hit to its person."""
import sys,json,tempfile,re
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K
def W(): w=K.Watch(Path(tempfile.mkdtemp())); return w,K._opened(K._closed(w),"the checkpoint")
def walk(x,p=""):
    if isinstance(x,dict):
        for k,v in x.items(): yield from walk(v,p+"/"+str(k))
    elif isinstance(x,(list,tuple)):
        for i,v in enumerate(x): yield from walk(v,p+f"[{i}]")
    else: yield p,x
w,world=W(); g=K.Game(w.tmp,world)
pat=re.compile(r"officer of the watch|general authority|tack ship|has the deck|may now",re.I)
snap=g.driver.snapshot() if hasattr(g.driver,"snapshot") else {}
for p,v in walk(snap):
    if isinstance(v,str) and pat.search(v) and "log" not in p: print("snap",p[:80],"=",v[:200])
for q in ("who has the deck","officer","what has the officer leave for","state","standing orders","who is on deck"):
    try: e=world.submit(q); print("ask",q,"->",e.text[:230].replace("\n"," / "))
    except Exception as x: print("ask",q,"RAISES",x)
from freesail.agents.harness import Harness
s=Harness(world,K.make_station(world,"watcher",None),K.Fake([K.Reply()],loop=True)); s.save_fn=lambda *_:None; s.start()
try:
    from freesail.agents import tools
    from freesail.world import reports
    t=json.dumps(reports.state(world.ship,world) if hasattr(reports,"state") else {},default=str)
except Exception as x: t=repr(x)
import inspect
fns=[n for n,f in inspect.getmembers(reports,inspect.isfunction) if n in("the_deck","deck_words","officers","stations","station_lines","stations_held")]; print(fns)
r=world.readings() if hasattr(world,"readings") else {}
for p,v in walk(r):
    if isinstance(v,str) and pat.search(v): print("read",p[:80],"=",v[:250])
