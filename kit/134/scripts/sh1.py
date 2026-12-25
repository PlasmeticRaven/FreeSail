import re,csv,ast
S="/scratch/"
T={}
for r in csv.reader(open(S+"inport/tests/timings.csv")):
    try: T[r[1].split("@")[0]]=float(r[0])
    except Exception: pass
ids=[l.strip().split("@")[0] for l in open(S+"shard1_tree.txt") if l.startswith("tests/") and "::" in l]
R=sorted(ids,key=lambda i:-T.get(i,0)); print(len(ids),len(T),[(i,T.get(i)) for i in R[:2]])
src={}
def fs(f):
    if f not in src:
        s=open(S+"inport/"+f).read(); L=s.splitlines(); src[f]={x.name:"\n".join(L[x.lineno-1:x.end_lineno]) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
    return src[f]
pat=re.compile(r": ?intent |intent bound|, intent: |intent=|set_intent")
out=[]
for k,i in enumerate(R):
    f,n=i.split("::"); n=n.split("[")[0]; F=fs(f); b=F.get(n,"")
    toks=set(re.findall(r"\w+",b)); hs=[h for h in toks if h in F and h!=n]
    if pat.search(b) or any(pat.search(F[h]) for h in hs): out.append((k,T.get(i),i))
print(len(out)); open(S+"sh1_ids.txt","w").write("\n".join(i for _,_,i in out))
for k,t,i in out:
    if 250<k<900: print(k,t,i[:170])
