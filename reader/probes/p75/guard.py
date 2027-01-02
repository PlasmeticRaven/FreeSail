"""V74: what the guard against a second sum refuses and what it lets by. From the tree's root."""
import sys; sys.path[:0]=[".","tests"]
from tests.test_sight import _names_the_horizon as N
for s in ("from freesail.world.geo import horizon_nm as far","reach = 2.08*(eye**0.5+h**0.5)","seen = nm <= min(vis, LIGHT_SEEN_NM)","if d <= 8*1852: saw=True","from freesail.world.sight import reach_nm","from freesail.world import geo as g\nh=g.__dict__['horizon'+'_nm']"): print(N(s),'|',s.replace(chr(10),' ; '))
