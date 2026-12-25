import os,shutil,subprocess
SRC="/home/user/wt-roads"; T="/tmp/claude-0/s/090418368502/scratchpad/p147/f359/plant369"
shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
for d in ("client","data","docs","freesail","pyproject.toml","tests","tools"):
    if os.path.isdir(f"{SRC}/{d}"): shutil.copytree(f"{SRC}/{d}",f"{T}/{d}",ignore=shutil.ignore_patterns("__pycache__","reviews","consent","references"))
    else: shutil.copy(f"{SRC}/{d}",f"{T}/{d}")
ST="data/charts/features/strait.yaml"; TA="data/ports/tarifa.yaml"; LO="data/charts/features/biscay-north.yaml"; LR="data/ports/la-rochelle.yaml"
def sub(f,a,b):
    s=open(f"{T}/{f}",encoding="utf-8").read(); assert a in s,(f,a); open(f"{T}/{f}","w",encoding="utf-8").write(s.replace(a,b,1))
P=[("nothing",[],lambda:None),
("Tarifa's road names no mark again, and the chart has none",[TA,ST],lambda:(sub(TA,"  feature: tarifa-offing\n",""),sub(ST,"    name: off the Isle of Tarifa\n","    name: some other place\n"))),
("Tarifa's mark moved two cables",[ST],lambda:sub(ST,"    lat_deg: 35.995\n    lon_deg: -5.585","    lat_deg: 35.9984\n    lon_deg: -5.585")),
("the mouth of the bay off Europa taken by another place",[ST],lambda:sub(ST,"  - id: tarifa-offing\n","  - id: another-mouth\n    kind: road\n    name: the mouth of the bay off Europa\n    lat_deg: 36.0\n    lon_deg: -5.6\n    height_m: 0\n    source: planted\n\n  - id: tarifa-offing\n")),
("Lorient's mark back at its old place",[LO],lambda:sub(LO,"lat_deg: 47.73483\n    lon_deg: -3.35093","lat_deg: 47.7333\n    lon_deg: -3.3476")),
("La Rochelle's mooring moved by its file alone",[LR],lambda:sub(LR,"lat_deg: 46.1570","lat_deg: 46.1540")),]
for n,fs,do in P:
    do(); r=subprocess.run(["python3","-m","pytest","-q","--tb=line","-p","no:cacheprovider","tests/test_ports.py","-k","7_1117 or 7_1121"],cwd=T,capture_output=True,text=True)
    f=sorted({k for k in ("7_1117","7_1121") for l in r.stdout.splitlines() if l.startswith("FAILED") and k in l}); e=[l for l in r.stdout.splitlines() if "AssertionError" in l]; print(f"| {n} | {', '.join(f) or 'NOTHING'} | {e[0].split('AssertionError')[1][:120] if e else r.stdout.splitlines()[-1][:80]}",flush=True)
    for f in fs: shutil.copy(f"{SRC}/{f}",f"{T}/{f}")
