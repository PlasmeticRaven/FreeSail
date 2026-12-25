# ruff: noqa
"""What differs between the two roads of the next save: python log_diff.py <dir of next_save.py>"""
import sys
from freesail.core import replay
from freesail.api.session import ship_factory
v=[replay.load_report(f"{sys.argv[1]}/{n}.json",ship_factory)[0] for n in("n","n-r")]
for k in v[0].hulls:
    a,b=([(e.tick,e.kind,e.text) for e in x.hulls[k].log] for x in v); print(k,len(a),len(b),"only by checkpoint",[x for x in a if x not in b][:4],"only by replay",[x for x in b if x not in a][:4])
