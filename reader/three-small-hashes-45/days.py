# ruff: noqa
"""Shipped scenarios begun as the harbour begins them, sailed with no order: every ship's log and place. python days.py make <dir> <seconds> <scenario ...> | open <dir>"""
import sys, json, shutil, tempfile, hashlib
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.core import replay
from freesail.api.session import ship_factory
def st(w): return {str(k):{"log":hashlib.sha256(str([(e.tick,e.kind,e.text) for e in h.log if e.kind!="captain.has_her"]).encode()).hexdigest()[:12],"n":len(h.log),"at":[round(h.position.lat_deg,7),round(h.position.lon_deg,7)] if h.position else None} for k,h in w.hulls.items()}|{"sea":[[v.name,round(v.position.lat_deg,6),round(v.position.lon_deg,6)] for v in w.vessels.vessels]}
if __name__=="__main__":
    d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
    if sys.argv[1]=="make":
        for n in sys.argv[4:]:
            w=scenario_world(R/"data"/"scenarios"/f"{n}.yaml",int(sys.argv[3])); replay.save_to_file(w,d/f"{n}.json"); (d/f"{n}.was").write_text(json.dumps(st(w))); print(n,{k:v["log"] for k,v in st(w).items() if k!="sea"},flush=True)
    else:
        for f in sorted(d.glob("*.json")):
            s=json.loads(f.with_suffix(".was").read_text())
            for cp in(1,0):
                q=Path(tempfile.mkdtemp())/"g.json"; shutil.copy(f,q); cp and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
                g,r=replay.load_report(q,ship_factory); a=json.loads(json.dumps(st(g))); print(f.stem,r.how,"THE SAME" if a==s else "PARTS "+str([k for k in s if s[k]!=a.get(k)]),[t[:260] for t in r.words if "parted" in t],flush=True)
