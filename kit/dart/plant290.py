import shutil,subprocess,sys,os,re
from pathlib import Path
S=Path("/scratch/p147/dart"); src=Path("/home/user/wt-290"); T=S/"plant290"; shutil.rmtree(T,ignore_errors=True); T.mkdir()
for x in ("tests","freesail","tools","client"): shutil.copytree(src/x,T/x,ignore=shutil.ignore_patterns("__pycache__"))
for x in ("docs","pyproject.toml"): os.symlink(src/x,T/x)
(T/"data").mkdir(); (T/"data/charts").mkdir()
for x in (src/"data").iterdir():
    if x.name!="charts": os.symlink(x,T/"data"/x.name)
for x in (src/"data/charts").iterdir():
    if x.name!="features": os.symlink(x,T/"data/charts"/x.name)
shutil.copytree(src/"data/charts/features",T/"data/charts/features")
F="data/charts/features/channel-west.yaml"
def sub(p,a,b):
    def f():
        q=T/p; s=q.read_text("utf-8"); assert s.count(a)==1,(p,s.count(a),a[:60]); q.write_text(s.replace(a,b),"utf-8")
    return p,f
K="    marks: [mylor-point]\n    far: {name: Killiganoon house, lat_deg: 50.22430, lon_deg: -5.07550}\n"
rock=(src/F).read_text("utf-8"); i=rock.index("- id: black-rock-falmouth"); m=re.search(r"    lat_deg: [\d.]+\n    lon_deg: [-\d.]+\n",rock[i:]); old=m.group(0); 
ctx=rock[i:i+m.end()]
P=[("nothing",None),
("the Black Rock's mark where it was",sub(F,ctx,ctx.replace(old,"    lat_deg: 50.14205\n    lon_deg: -5.03364\n"))),
("the Black Rock's mark two cables north",sub(F,ctx,ctx.replace(old,"    lat_deg: 50.14869\n    lon_deg: -5.03324\n"))),
("the eastern line to St Anthony's Head again",sub(F,K,"    marks: [mylor-point, st-anthony-head]\n")),
("Killiganoon house 400 m to the east",sub(F,K,K.replace("-5.07550","-5.06990"))),
("the house a feature that a lookout may raise",sub(F,"  - id: falmouth-eastern-channel\n","  - id: killiganoon\n    kind: town\n    name: Killiganoon house\n    lat_deg: 50.22430\n    lon_deg: -5.07550\n    height_m: 60\n    source: \"planted\"\n    says: \"planted\"\n\n  - id: falmouth-eastern-channel\n")),
("the page not given the house",sub("freesail/api/queries.py","                **({\"far\": dict(f.far)} if f.far else {}),\n","")),
("the line's bearing answered by the near mark alone",sub("freesail/world/reckoning.py","        if transit.far:\n","        if False:\n")),
("the map's line from the house to the near mark, ashore",sub("client/map.js","return (f.far ? [other, near, f] : [near, other])","return (f.far ? [other, near] : [near, other])")),
]
for name,pl in P:
    keep=None
    if pl: keep=(T/pl[0]).read_text("utf-8"); pl[1]()
    r=subprocess.run([sys.executable,"-m","pytest","tests/test_chart_waters.py","tests/test_map_view.py","-k","7_1100 or 7_1103 or 7_1104","-p","no:cacheprovider","--tb=line","-vv","-n","0"],cwd=T,capture_output=True,text=True)
    f=sorted(set(re.findall(r"^FAILED \S+::(test_truth_\d+_\d+b?)",r.stdout,re.M))|set(re.findall(r"^ERROR \S+::(test_truth_\d+_\d+b?)",r.stdout,re.M)))
    print(f"{name:55s} | {', '.join(f) if f else [l for l in r.stdout.splitlines() if ' passed' in l or 'failed' in l or 'error' in l][-1:]}",flush=True)
    if pl: (T/pl[0]).write_text(keep,"utf-8")
