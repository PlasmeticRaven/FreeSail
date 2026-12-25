import sys,os; sys.path.insert(0,os.getcwd())
from freesail.ui.server import prepare_game, server_parser, Driver
import json,re
sc,hrs,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
g=prepare_game(server_parser().parse_args(["--scenario",sc])); w=getattr(g,'world',None) or (g[0] if isinstance(g,tuple) else g)
d=Driver(w); d.hold(); d.emit_snapshot=lambda *a,**k:None
PLAN=[(0.02,'come to an anchor'),(0.2,'the strangers'),(0.3,'places'),(0.4,'send the boat ashore for the prices'),(1.6,'go ashore'),(3.0,'the prices'),(3.1,'eat'),(3.3,'come aboard'),(5.0,'heave the log'),(5.2,'send the boat ashore with the boatswain'),(6.5,'eat'),(6.6,'sleep')]
t=0
for h,x in PLAN+[(hrs,None)]:
    n=int(h*3600)-t; w.run(max(0,n)); t+=max(0,n)
    if x:
        try: e=d.submit(x); print(f'{h:5}',x,'->',e.kind,' '.join(e.text.split())[:150])
        except Exception as ex: print(x,'EXC',ex)
open(out,'w').write('\n'.join(f"{e.tick} {hh.ship.name} {e.kind} [{e.actor}] {e.text}" for hh in w.hulls.values() for e in hh.log))
print(sc,{hh.ship.name:(len(hh.log),str(hh.log.digest())[:14]) for hh in w.hulls.values()})
