"""python3 index.py ROOT check|write: every region's features index and the manifest's two counts, by the tool's own build_index, beside what is on file."""
import sys,os,json,re; root,way=sys.argv[1:3]; sys.path[:0]=[root,root+"/tools"]; os.chdir(root)
import yaml, build_charts as b
from pathlib import Path
M=Path("data/charts/manifest.yaml"); text=M.read_text(encoding="utf-8"); m=yaml.safe_load(text); bad=0; new=text
for r,v in m["regions"].items():
    if not v.get("features"): continue
    fs=yaml.safe_load(Path("data/charts",v["features"]).read_text(encoding="utf-8")); fs=fs["features"] if isinstance(fs,dict) else fs
    ix=Path("data/charts",v["index"]); want=json.dumps(b.build_index(fs),indent=0); have=ix.read_text(encoding="utf-8")
    kinds={}
    for f in fs: kinds[f["kind"]]=kinds.get(f["kind"],0)+1
    kinds=dict(sorted(kinds.items())); w=[]
    if json.loads(have)!=json.loads(want):
        a={i for c in json.loads(have)["cells"].values() for i in c}; z={i for c in json.loads(want)["cells"].values() for i in c}
        w.append(f"index: wanting {sorted(z-a)} left over {sorted(a-z)}"+("" if a!=z else " (a mark in the wrong cell, or the order)"))
        if way=="write": ix.write_text(want,encoding="utf-8")
    elif have!=want: w.append("index: the same, written otherwise")
    if v.get("feature_count")!=len(fs) or v.get("features_by_kind")!=kinds:
        w.append(f"counts: {v.get('feature_count')} for {len(fs)}")
        if way=="write":
            i=new.index(f"\n  {r}:\n"); j=re.search(r"\n  [a-z][a-z0-9-]*:\n",new[i+5:]); j=i+5+j.start() if j else len(new); s=new[i:j]
            s2=re.sub(r"(\n    feature_count: )\d+",rf"\g<1>{len(fs)}",s,count=1)
            k=s2.index("\n    features_by_kind:"); e=re.compile(r"\n    [a-z_]+:|\Z").search(s2,k+10).start()
            s2=s2[:k]+"\n    features_by_kind:"+"".join(f"\n      {a}: {n}" for a,n in kinds.items())+s2[e:]; new=new[:i]+s2+new[j:]
    if w: bad+=1; print(r,"; ".join(w))
if way=="write" and new!=text:
    q=yaml.safe_load(new)
    for r,v in q["regions"].items():
        for k in v:
            if k not in("feature_count","features_by_kind"): assert v[k]==m["regions"][r][k],(r,k)
    assert {k:v for k,v in q.items() if k!="regions"}=={k:v for k,v in m.items() if k!="regions"}; M.write_text(new,encoding="utf-8")
print(root,"regions apart:",bad)
