import json,re,sys,yaml,glob
ROOT="/home/user/wt-size/data/charts/features/"
D=json.load(open("/scratch/p147/f330/decided.json"))
R=json.load(open("/scratch/p147/f330/dangers.json")); REG={f["id"]:r for r,f in R}; OLD={f["id"]:f.get("extent_m") for _,f in R}
ADD={ # the size's own words, where the entry has them not
"the-homestone":"; Imray 1874, p. 71: the rocky ledge ''is not more than 300 feet in extent''",
"runnel-stone":": ''a small rock about 4 yards long and 2 yards broad''",
"udder-rock":": ''about 80 feet in length and 20 feet in breadth''",
"wolf-rock":"; Imray 1874, p. 100: ''about 180 feet in length by 130 feet in breadth at low water spring tides, and is bold all round''",
"the-knap":"; White, p. 33: the same marks keep a ship ''one-third of a cables length to the westward of the Knap''",
"the-blackstone-dartmouth":"; Imray 1874, p. 72: ''a large rugged rock'', and a sunken rock ''80 feet from its eastern point''",
"penwin-and-vaze":": the two ''distant asunder one cables length''",
"black-rock-falmouth":"; the six-inch Ordnance sheet, second edition: the rock some 60 m long",
}
NOTE={"the-blackstone-dartmouth":"24 m to the sunken rock by Imray, the rock's own half JUDGEMENT","black-rock-falmouth":"was 100; the rock's half length and ten metres","wolf-rock":"was 100","meixidos":"was 180, the whole breadth for the half","torre-bermeja-rock":"was 60; a ship's length halved","filfla":"was 120","juan-vela":"was 100; a ship's hull halved","la-perla":"was 150; two ships' lengths","tangier-shoal":"was 60","torre-blanca-laja":"was 60; a ship's hull halved","sorelle":"was 300; the head's own cable across","the-knap":"its foul ground on the channel's side","la-lavandiere":"steep-to: pushed off with an oar","toulinguet":"two ships' lengths, the pilot's own berth","la-muela":"twice a frigate's boat","turdeiro":"a launch","biduido":"a boat","pierre-au-vrach":"a boat","roustel":"to the sunken rock by it","penwin-and-vaze":"the two rocks together"}
files={}
def blocks(t): return [(m.start(),m.group(1),m.group(2)) for m in re.finditer(r"^( *)- id: (\S+)\s*$",t,re.M)]
n=0
for i,r in REG.items():
    by="source" if i in D["source"] else "judged" if i in D["judged"] else None
    if not by: continue
    t=files.setdefault(r,open(ROOT+r+".yaml",encoding="utf-8").read()); B=blocks(t); k=next(j for j,b in enumerate(B) if b[2]==i); a=B[k][0]; z=B[k+1][0] if k+1<len(B) else len(t); e=t[a:z]; pad=B[k][1]+"  "
    val=D["source"].get(i,D["judged"].get(i)); val=int(val) if float(val)==int(val) else val; note=("  # "+NOTE[i]) if i in NOTE else ""
    m=re.search(r"^%sextent_m: .*$"%pad,e,re.M)
    if m:
        line=m.group(0)
        if OLD[i]!=val: line="%sextent_m: %s"%(pad,val)
        elif not note: pass
        e=e[:m.start()]+line+"\n%sextent_by: %s%s"%(pad,by,note)+e[m.end():]
    else:
        m=re.search(r"^%sdries_m: .*$"%pad,e,re.M) or re.search(r"^%sheight_m: .*$"%pad,e,re.M); e=e[:m.end()]+"\n%sextent_m: %s\n%sextent_by: %s%s"%(pad,val,pad,by,note)+e[m.end():]
    if i in ADD:
        m=re.search(r"^%ssource: (.*)$"%pad,e,re.M); s=m.group(1).rstrip(); w=ADD[i]
        if s[-1]=='"': s=s[:-1]+w.replace("''","'")+'"'
        elif s[-1]=="'" and s[0]=="'": s=s[:-1]+w+"'"
        else: assert 0,(i,s[-60:])
        e=e[:m.start(1)]+s+e[m.end(1):]
    files[r]=t[:a]+e+t[z:]; n+=1
for r,t in files.items(): open(ROOT+r+".yaml","w",encoding="utf-8").write(t)
print(n,"entries in",len(files),"files")
A={}
for p in glob.glob(ROOT+"*.yaml"):
    if p.endswith("index.json"): continue
    for f in yaml.safe_load(open(p,encoding="utf-8"))["features"]: A[f["id"]]=f
bad=[(i,A[i].get("extent_m"),A[i].get("extent_by")) for i in REG if (A[i].get("extent_m") or None)!=(D["source"].get(i) or D["judged"].get(i)) ]
print("differ from the reading:",bad)
