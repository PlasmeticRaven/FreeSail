import os,shutil,subprocess
SRC="/home/user/wt-roads"; T="/tmp/claude-0/s/090418368502/scratchpad/p147/f359/plant369g"
shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
for d in ("client","data","docs","freesail","pyproject.toml","tests","tools"):
    if os.path.isdir(f"{SRC}/{d}"): shutil.copytree(f"{SRC}/{d}",f"{T}/{d}",ignore=shutil.ignore_patterns("__pycache__","reviews","consent","references"))
    else: shutil.copy(f"{SRC}/{d}",f"{T}/{d}")
ST="data/charts/features/strait.yaml"; IX="data/charts/features/strait.index.json"; MF="data/charts/manifest.yaml"; CE="data/ports/ceuta.yaml"
def sub(f,a,b):
    s=open(f"{T}/{f}",encoding="utf-8").read(); assert a in s,(f,a); open(f"{T}/{f}","w",encoding="utf-8").write(s.replace(a,b,1))
G="  - id: ceuta-off-the-almina\n    kind: road\n    name: off the Almina\n    lat_deg: 35.91\n    lon_deg: -5.305\n    height_m: 0\n    source: planted\n\n  - id: europa-point\n"
P=[("nothing",[],lambda:None),
("a mark left out of its region's index",[IX],lambda:sub(IX,'"tangier-bay-mouth",\n',"")),
("a mark moved half a degree and the index not written",[ST],lambda:sub(ST,"    lat_deg: 35.8\n    lon_deg: -5.79\n","    lat_deg: 35.8\n    lon_deg: -5.29\n")),
("the manifest's count of the strait's features one behind",[MF],lambda:sub(MF,"feature_count: 101","feature_count: 100")),
("Ceuta's road marked again, index and all left alone",[ST],lambda:sub(ST,"  - id: europa-point\n",G)),]
for n,fs,do in P:
    do(); r=subprocess.run(["python3","-m","pytest","-q","--tb=line","-p","no:cacheprovider","tests/test_ports.py","tests/test_chart.py","-k","7_1117 or 7_1121 or 7_1122"],cwd=T,capture_output=True,text=True)
    f=sorted({k for k in ("7_1117","7_1121","7_1122") for l in r.stdout.splitlines() if l.startswith("FAILED") and k in l}); e=[l for l in r.stdout.splitlines() if "AssertionError" in l]; print(f"| {n} | {', '.join(f) or 'NOTHING'} | {e[0].split('AssertionError')[1][:120] if e else r.stdout.splitlines()[-1][:80]}",flush=True)
    for f in fs: shutil.copy(f"{SRC}/{f}",f"{T}/{f}")
