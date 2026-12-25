"""Cartagena's plants, each on a clean copy. python3 plant.py"""
import os,shutil,subprocess,re
S="/scratch/p147"; SRC="/home/user/wt-cart"; T=S+"/carta/plant/tree"
if not os.path.isdir(T):
    os.makedirs(T)
    for d in ("client","data","docs","freesail","pyproject.toml","tests","tools"):
        (shutil.copytree if os.path.isdir(f"{SRC}/{d}") else shutil.copy)(f"{SRC}/{d}",f"{T}/{d}",**({"ignore":shutil.ignore_patterns("__pycache__")} if os.path.isdir(f"{SRC}/{d}") else {}))
def back(f): shutil.copy(f"{SRC}/{f}",f"{T}/{f}")
def sub(f,a,b,n=1):
    s=open(f"{T}/{f}",encoding="utf-8").read(); assert a in s,(f,a); open(f"{T}/{f}","w",encoding="utf-8").write(s.replace(a,b,n))
FE="data/charts/features/mediterranean-west.yaml"; PO="data/ports/cartagena.yaml"; BC="tools/build_charts.py"; ST="data/tides/streams.yaml"
def old(f): open(f"{T}/{f}","wb").write(subprocess.run(["git","-C",SRC,"show","2d32b1c8f:"+f],capture_output=True,check=True).stdout)
TI=["data/charts/tiles/2/133728_-4416.npz","data/charts/tiles/2/135264_-4416.npz","data/charts/tiles/3/135008_-3648.npz","data/charts/tiles/3/135264_-3648.npz"]
P=[("the modern port's four tiles again",TI,lambda:[old(f) for f in TI]),
("the Laxa where it was",[FE],lambda:sub(FE,"lat_deg: 37.58914\n  lon_deg: -0.98342","lat_deg: 37.5878\n  lon_deg: -0.9791")),
("the Navidad's fort where it was",[FE],lambda:sub(FE,"lat_deg: 37.58558\n  lon_deg: -0.98568","lat_deg: 37.5873\n  lon_deg: -0.9845")),
("the open sea's stream through the harbour",[ST],lambda:sub(ST,"polygon: [[37.5775, -0.9960], [37.5775, -0.9690], [37.6020, -0.9690], [37.6020, -0.9960]]","polygon: [[37.0, -3.9960], [37.0, -3.9690], [37.01, -3.9690], [37.01, -3.9960]]")),
("the road at the old mark",[PO],lambda:sub(PO,"  feature: cartagena-bay\n  name: the Bay of Cartagena\n  lat_deg: 37.59115\n  lon_deg: -0.97910","  name: the Bay of Cartagena\n  lat_deg: 37.5910\n  lon_deg: -0.9852")),
("the frame's water left as it is",[BC],lambda:sub(BC,"sub[low] = floor[low]","pass")),
("the farthest sounding for the nearest",[BC],lambda:sub(BC,"nearest = np.argmin(","nearest = np.argmax(")),
("a sounding ashore let by",[BC],lambda:sub(BC,"            if astray:","            if False:")),
("the sheet's low water taken off and not added",[BC],lambda:sub(BC,"above - rows[:, 2] * unit","-above - rows[:, 2] * unit"))]
for name,files,do in P:
    do()
    r=subprocess.run(["python3","-m","pytest","--slow","-q","--tb=no","-p","no:cacheprovider","tests/test_chart_waters.py","-k","7_111"],cwd=T,capture_output=True,text=True)
    f=sorted(set(re.findall(r"FAILED \S+::(\S+)",r.stdout)))
    print(f"| {name} | {', '.join(x[:60] for x in f) or 'NOTHING'} | {r.stdout.strip().splitlines()[-1]}",flush=True)
    for x in files: back(x)
