"""named.py ROOT WORD... : node ids of the tests whose own text, or a module constant or helper of their file that they name (to depth 2), has one of the words."""
import ast,sys,glob,re,os
root,*W=sys.argv[1:]; os.chdir(root); pat=re.compile("|".join(r"(?<![\w-])"+re.escape(w)+r"(?![\w-])" for w in W))
for f in sorted(glob.glob("tests/test_*.py")):
    src=open(f,encoding="utf-8").read()
    if not pat.search(src): continue
    L=src.split("\n"); T=ast.parse(src); seg={}
    for n in T.body:
        a=min([n.lineno]+[d.lineno for d in getattr(n,"decorator_list",[])]); t="\n".join(L[a-1:n.end_lineno])
        for k in ([n.name] if hasattr(n,"name") else [x.id for x in getattr(n,"targets",[getattr(n,"target",None)]) if isinstance(x,ast.Name)]): seg[k]=t
    hit={k for k,t in seg.items() if pat.search(t)}
    for _ in range(2): hit|={k for k,t in seg.items() if k not in hit and k.startswith(("test_",)) and any(re.search(rf"\b{re.escape(h)}\b",t) for h in hit if not h.startswith("test_"))}
    for k in seg:
        if k in hit and k.startswith("test_"): print(f"{f}::{k}")
