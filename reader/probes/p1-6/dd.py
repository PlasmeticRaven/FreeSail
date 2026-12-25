import json,sys
a,b=[json.load(open(x)) for x in sys.argv[1:3]]
print([k for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)])
