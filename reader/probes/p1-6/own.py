import json,sys,pathlib
from freesail.core import replay as R; from freesail.api.session import ship_factory
for f in sys.argv[1:]:
    d=json.load(open(f)); d["end_tick"]=d["end_tick"]; w=R.replay(d,ship_factory,until_tick=3600)
    ref=json.load(open(f.replace("-page","-none"))) ; v=R.replay(ref,ship_factory,until_tick=3600)
    print(pathlib.Path(f).name,"replayed to",w.clock.tick,w.log.digest()[:12],"unwatched game's save",v.log.digest()[:12],w.position==v.position)
