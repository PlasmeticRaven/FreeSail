"""V70: a consort's guns on the page by tree: the whole of what is served of a ship in sight, all but `carriages`, and the drawing's keys."""
from foe import *; import hashlib
w,b=go("france","british",400,True); s=queries.snapshot(w)["ships"][0]["snap"]; s.pop("carriages",None); print(sorted(s),hashlib.sha1(json.dumps(s,sort_keys=True,default=str).encode()).hexdigest()[:10])
