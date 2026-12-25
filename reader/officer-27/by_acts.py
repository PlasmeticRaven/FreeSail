# ruff: noqa
"""One save replayed by its stations' acts on whichever build is on the path: every field, to a file."""
import sys,json,hashlib
a,o=sys.argv[1:3]
from world_same import flat
from freesail.core import replay
from freesail.api.session import ship_factory
v=replay.replay(json.load(open(a)),ship_factory,road=replay.BY_ACTS); v.run(300)
json.dump([v.log.digest(),{k:repr(x)[:300] for k,x in flat(v.__dict__).items()}],open(o,"w"))
