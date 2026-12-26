# ruff: noqa
"""A save opened as another build's (by its acts). python acts.py <dir> <name>... (cwd a tree)"""
import sys, json, shutil, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
D,names=Path(sys.argv[1]),sys.argv[2:]; sys.argv=["told.py","open","/nonexistent-dir-of-none"]
Path.mkdir=(lambda f:lambda s,*a,**k: None if "nonexistent" in str(s) else f(s,*a,**k))(Path.mkdir)
import told
from freesail.core import replay
from freesail.api.session import ship_factory
for n in names:
    j=json.loads((D/f"{n}.json").read_text()); s0,s1,to=json.loads((D/f"{n}.was").read_text())
    print(n,"build",j.get("build"),"acts" in j, [k for k in j if "build" in k])
    j["build"]="another"; 
    if "builds" in j: j["builds"]=["another"]
    for cp in (1,0):
        q=Path(tempfile.mkdtemp())/"g.json"; q.write_text(json.dumps(j)); cp and shutil.copy(D/f"{n}.checkpoint",q.with_suffix(".checkpoint"))
        g,r=replay.load_report(q,ship_factory); a=told.st(g); g.run(to-g.clock.tick)
        print("  ",r.how,a==s0,told.st(g)==s1,g.captain.aside,[t[:260] for t in r.words],flush=True)
