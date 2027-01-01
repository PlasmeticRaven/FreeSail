import sys,re
p="freesail/core/fault.py"; t=open(p).read(); k=sys.argv[1]
a="    if any(hid not in now for hid in hulls):\n"
b="                agents[_there(*placed)] = placed[0]\n"
if k=="hulls": assert t.count(a)==1; t=t.replace(a,"    if False and any(hid not in now for hid in hulls):\n")
if k=="stations": assert t.count(b)==1; t=t.replace(b,"                agents[str(placed[2].name)] = placed[0]\n")
if k=="all": 
    c='    now = world.__dict__.get("hulls")\n    if now is None:\n        return\n    if any('; assert t.count(c)==1; t=t.replace(c,c.replace("    if now is None:","    if True:"))
open(p,"w").write(t)
