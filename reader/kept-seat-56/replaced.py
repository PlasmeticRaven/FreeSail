# ruff: noqa
"""Another game begun in place of the one a chat client's officer is seated in; then the model says it goes."""
import sys,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from test_mcp_server import frigate_world
for name,args in (("stand_down",{"note":"Going."}),("opt_out",{"reason":"Enough."}),("opt_out",{"reason":"Enough.","final":True}),("say",{"text":"I go. FREESAIL-OPT-OUT enough"}),("journal",{"note":"FREESAIL-OPT-OUT enough"}),("stand_by",{"until":"eight bells","note":"FREESAIL-OPT-OUT"})):
    t=Path(tempfile.mkdtemp()); s=KS.Seated(t); old=s.g.driver.world; oh=s.h; s.g.driver.replace_world(frigate_world(seed=11))
    try: said=s.b.serve(name,args)
    except Exception as x: said="RAISES "+repr(x)
    new=s.g.driver.world.agents.get(KS.OFFICER)
    print("==",name,args,"\n   ",said[:330].replace("\n"," / "),"\n    bridge phase",s.b.phase,"| seated in the new game:",bool(new and not new.agent.released),"| in the old: released",oh.agent.released,[ (l.how) for l in oh.agent.leavings])
