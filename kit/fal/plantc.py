"""The course's plants and the step's others, each on a clean copy."""
import os,shutil,subprocess,re
S="/scratch/p147"; SRC="/home/user/wt-290"; T=S+"/fal/plant"
shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
for d in ("client","data","docs","freesail","pyproject.toml","tests","tools"):
    (shutil.copytree if os.path.isdir(f"{SRC}/{d}") else shutil.copy)(f"{SRC}/{d}",f"{T}/{d}",**({"ignore":shutil.ignore_patterns("__pycache__")} if os.path.isdir(f"{SRC}/{d}") else {}))
def back(f): shutil.copy(f"{SRC}/{f}",f"{T}/{f}")
def sub(f,a,b):
    s=open(f"{T}/{f}",encoding="utf-8").read(); assert a in s,(f,a); open(f"{T}/{f}","w",encoding="utf-8").write(s.replace(a,b,1))
PO="data/ports/falmouth.yaml"; FE="data/charts/features/channel-west.yaml"
P=[("nothing",[],lambda:None),("the course out S by E again",[PO],lambda:sub(PO,"course_out_deg: 158","course_out_deg: 169")),
("the pilot silent on the bank",[PO],lambda:sub(PO," Go out with the ebb; and in a ship of the line come no nearer St Mawes Bank than eight or nine fathoms, for its edge is steep.","")),
("the rock's mark where it was",[FE],lambda:sub(FE,"lat_deg: 50.14536","lat_deg: 50.14205"))]
for name,files,do in P:
    do(); r=subprocess.run(["python3","-m","pytest","--slow","-q","--tb=no","-p","no:cacheprovider","tests/test_chart_waters.py","tests/test_ports.py","-k","7_1110 or 7_1104 or 7_1100 or 7_839 or outward_bound_in_the_cutter or comes_off_in_his_cutter"],cwd=T,capture_output=True,text=True)
    f=sorted(set(re.findall(r"FAILED \S+::(\S+)",r.stdout))); print(f"| {name} | {', '.join(x[:70] for x in f) or 'NOTHING'} | {r.stdout.strip().splitlines()[-1]}",flush=True)
    for x in files: back(x)
