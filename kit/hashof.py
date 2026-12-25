"""The build_hash the tool would write for a tree at a ref (no build): python3 hashof.py REPO REF|WORK"""
import sys,subprocess,hashlib,re,yaml,os
repo,ref=sys.argv[1:3]
def ls(d): 
    if ref=="WORK": return sorted(os.path.join(r,f)[len(repo)+1:] for r,_,fs in os.walk(f"{repo}/{d}") for f in fs)
    return subprocess.run(["git","-C",repo,"ls-tree","-r","--name-only",ref,d],capture_output=True,text=True).stdout.split("\n")
def rd(p): return open(f"{repo}/{p}","rb").read() if ref=="WORK" else subprocess.run(["git","-C",repo,"show",f"{ref}:{p}"],capture_output=True).stdout
tool=rd("tools/build_charts.py"); src=tool.decode()
key=lambda p:tuple(p.split("/"))
hand=[p for p in sorted(ls("data/charts/features"),key=key) if re.fullmatch(r"data/charts/features/[^/]+\.yaml",p)]+[p for p in sorted(ls("data/charts/overrides"),key=key) if re.fullmatch(r"data/charts/overrides/[^/]+/[^/]+\.yaml",p)]+[p for p in sorted(ls("data/charts/ground"),key=key) if re.fullmatch(r"data/charts/ground/[^/]+\.yaml",p)]
c=re.search(r"TIDES_CONSTITUENTS\s*=\s*(.+)",src).group(1); con="data/tides/"+re.search(r'"([^"]+\.\w+)"',c).group(1); hand.append(con)
m=yaml.safe_load(rd("data/charts/manifest.yaml")); h=hashlib.sha256(tool)
for p in hand: h.update(rd(p))
for sid,s in m["sources"].items():
    for f in s.get("fetched") or []: h.update(str(f["sha256"]).encode())
print(ref,"on file",m["build_hash"],"worked out",h.hexdigest()[:16],len(hand),con)
