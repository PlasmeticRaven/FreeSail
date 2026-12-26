# ruff: noqa
"""Can an order not the player's be taken for the player's hand, or a hand be missed? The harbour's other openings: a book of standing orders, a seat, a watcher; no scenario; a consort's captain. python other.py"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from freesail.ui.server import prepare_game, server_parser
def said(w): return [(e.tick,e.kind.split(".")[-1],e.text[:90]) for e in w.log if e.kind in("captain.aside","captain.has_her")]
def g(*a): return prepare_game(server_parser().parse_args(list(a)),say=lambda _l:None)
sc=str(R/"data/scenarios/encounter.yaml"); book=next(iter(sorted((R/"data/scenarios").glob("*.orders"))))
import glob
books=[p for p in glob.glob(str(R/"data/standing_orders/*"))+glob.glob(str(R/"data/**/*.orders"),recursive=True)][:3]; print(books)
for n,a in {"plain":["--scenario",sc],"a book at the opening":["--scenario",sc,"--standing-orders",books[0]],"the officer's seat":["--scenario",sc,"--seat","officer"],"no scenario":[]}.items():
    try: w=g(*a); b=w.captain.aside; w.run(400); print(n,"| begun_with",w.begun_with,"inputs",len(w.inputs),"| aside at the opening",b,"at 400 s",w.captain.aside,"intent",getattr(w.captain.intent,"words",None),said(w)[:3])
    except Exception as e: print(n,type(e).__name__,str(e)[:200])
w=g("--scenario",sc); w.run(20); x=[h for h in w.hulls.values() if h is not w.own]; print("consorts",[(h.ship.name,h.captain.commands,said(h)) for h in x])
from freesail.world import captains
if x: e=x[0].submit("steer north"); print("an order given aboard her:",e.kind,x[0].captain.aside,said(x[0]))
