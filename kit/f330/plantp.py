"""The pass's plants, each on a clean copy. python3 plantp.py"""
import os,shutil,subprocess,re
S="/scratch/p147"; SRC="/home/user/wt-size"; T=S+"/f330/plantp"
shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
subprocess.run(f"git -C {SRC} archive pass client data freesail tests tools docs pyproject.toml | tar -x -C {T}",shell=True,check=True)
subprocess.run(["cp","-r",T+"/data/charts/features",T+"/f0"]); shutil.copy(T+"/tools/chart_heads.py",T+"/ch0")
def back(): shutil.rmtree(T+"/data/charts/features"); shutil.copytree(T+"/f0",T+"/data/charts/features"); shutil.copy(T+"/ch0",T+"/tools/chart_heads.py")
def row(region,rid,a,b):
    p=f"{T}/data/charts/features/{region}.yaml"; s=open(p,encoding="utf-8").read(); i=s.index(f"- id: {rid}\n"); j=s.find("\n  - id:",i); j=len(s) if j<0 else j
    e=s[i:j]; n,k=re.subn(a,b,e,count=1,flags=re.M); assert k,(rid,a); open(p,"w",encoding="utf-8").write(s[:i]+n+s[j:])
def tool(a,b):
    p=T+"/tools/chart_heads.py"; s=open(p,encoding="utf-8").read(); assert a in s,a; open(p,"w",encoding="utf-8").write(s.replace(a,b,1))
P=[("nothing",lambda:None),
("a size that says nobody gave it",lambda:row("channel-mid","the-blackstone-dartmouth",r"^    extent_by:.*\n","")),
("a size by the book with words the book has not",lambda:row("channel-west","runnel-stone",r"^    extent_words:.*$","    extent_words: \"twelve yards long\"")),
("the Wolf at 100 m again",lambda:row("channel-west","wolf-rock",r"^    extent_m:.*$","    extent_m: 100")),
("a rock with no size that says it is judged",lambda:row("channel-west","rose-rock",r"^    kind:","    extent_by: judged\n    kind:")),
("the Runnelstone a metre under the datum again",lambda:row("channel-west","runnel-stone",r"^    dries_m:.*$","    dries_m: -1")),
("the Udder's words told of high water",lambda:row("channel-west","udder-rock",r"^    at:.*$","    at: high water")),
("the Bishop three metres over the datum again",lambda:row("channel-west","bishop-rock",r"^    dries_m:.*$","    dries_m: 3")),
("low water worked out without the sun's tide",lambda:tool("return float(mean - spring)","return float(mean - moon)")),
("the flood told for the ebb",lambda:tool('turn if way == "ebb" else -turn','-turn if way == "ebb" else turn')),
("a head worked out in the Strait, whose tide has another sea's level",lambda:row("strait",re.search(r"- id: (\S+)\n    kind: (?:rock|drying|ledge)",open(T+"/f0/strait.yaml",encoding="utf-8").read()).group(1),r"^    kind:","    at: low water\n    at_m: 0\n    kind:"))]
for name,do in P:
    do(); r=subprocess.run(["python3","-m","pytest","--slow","-q","--tb=no","-p","no:cacheprovider","tests/test_chart_waters.py","tests/test_chart_tools.py","-k","7_1111 or 7_1116"],cwd=T,capture_output=True,text=True)
    f=sorted(set(re.findall(r"FAILED \S+::test_(truth_\d_\d+[a-z]?)",r.stdout))); print(f"| {name} | {', '.join(f) or 'NOTHING'} | {(r.stdout.strip().splitlines() or ['?'])[-1][:120]}",flush=True); back()
