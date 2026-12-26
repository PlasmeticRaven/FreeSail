# the form of a fight's lines: kinds, data keys, words with the numbers and names taken out: this tree's set against the other's. form.py <stem...> prints a json
import sys,os,json,re; sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.api.session import ship_factory
o={}
for f in sys.argv[2:]:
    g,_=R.load_report(f,ship_factory)
    for q in g.hulls.values():
        for e in q.log: o.setdefault(e.kind,set()).add((tuple(sorted((e.data or {}).keys())),str(e.severity),str(e.actor)))
json.dump({k:sorted(map(str,v)) for k,v in o.items()},open(sys.argv[1],'w'))
