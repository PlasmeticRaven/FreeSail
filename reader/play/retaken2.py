import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import prizein as Z
from hands import *; from freesail.api.session import ship_factory
from freesail.world import prizes as P
for cap in (None,"ours"):
    w=replay.load_report("/tmp/claude-0/s/268865888708/scratchpad/b4/home900.json",ship_factory)[0]; w.run(300); A=list(crew(w.players).sailors); j=next(h for h in w.hulls.values() if h.ship.name.startswith("Deux")); E=list(crew(j).sailors); t=w.clock.tick
    P.retake(w,j.vessel,by="her own people rising" if not cap else "the Amazon coming up",how="retaken",captor=w.players.vessel if cap else None); w.run(120)
    m=[p for p in w.registry.persons() if "Ward" in p.name]; pr=j.ship.extra.get("prisoners")
    print("==",cap,Z.books(w),"| the eight are prisoners in her:",pr and sum(any(x is y for y in pr.crew.sailors) for x in E),"| Ward",[(p.home,p.hull,p.where,getattr(p,"confined_to",None)) for p in m]); o(w,"the prize"); o(w,"where is Mr Ward"); print("   told:",[e.text[:200] for e in w.players.log if e.tick>=t and ("Deux" in e.text or "Ward" in e.text)][:4])
    with w.as_hull(j): print("   her list:",w.submit("the people").text[-330:],"|",w.submit("the prisoners").text[:250])
