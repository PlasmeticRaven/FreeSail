import sys
from freesail.core import replay as R
from freesail.api import queries
for f in sys.argv[1:]:
    h,w=R.read_checkpoint(f); s=queries.snapshot(w); w.run(130); print(f[-14:],"sun",s["sun"],"->",queries.snapshot(w)["sun"])
    for hid,hull in list(w.__dict__["hulls"].items())[:4]:
        with w.as_hull(hull): print("   ",hid,queries.snapshot(w)["sun"],"own kept",hull.__dict__.get("_sun_served"))
