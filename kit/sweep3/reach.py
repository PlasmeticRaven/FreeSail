"""Known truths that can load Girgenti, San Fiorenzo or Dunkirk: by name, by a scenario that lists them, by every port's file, by a list of ports; through helpers, fixtures and module lists."""
import ast,re,glob,yaml,subprocess,sys
W={"girgenti","san-fiorenzo","dunkirk"}
sc=[f.split('/')[-1][:-5] for f in glob.glob('data/scenarios/*.yaml') if W&set(yaml.safe_load(open(f,encoding='utf-8')).get('ports') or [])]
print("scenarios that list one:",sc)
src=open('tests/test_known_truths.py',encoding='utf-8').read(); L=src.split('\n'); T=ast.parse(src)
body={}
for n in T.body:
    s='\n'.join(L[n.lineno-1:n.end_lineno])
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)): body[n.name]=(s,{x.id for x in ast.walk(n) if isinstance(x,ast.Name)}|{a.arg for x in ast.walk(n) if isinstance(x,ast.arguments) for a in x.args})
    elif isinstance(n,ast.Assign):
        for x in n.targets:
            if isinstance(x,ast.Name): body[x.id]=(s,{y.id for y in ast.walk(n) if isinstance(y,ast.Name)})
pat=re.compile(r"girgenti|san-fiorenzo|san_fiorenzo|dunkirk|port_files|"+"|".join(re.escape(x) for x in sc))
hit={k for k,(s,_) in body.items() if pat.search(s)}
while True:
    more={k for k,(s,u) in body.items() if k not in hit and u&hit}
    if not more: break
    hit|=more
names=sorted(k for k in hit if k.startswith('test_'))
out=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','--co','--slow','-m','slow','-qq','tests/test_known_truths.py'],capture_output=True,text=True).stdout
out=subprocess.run([sys.executable,'-m','pytest','-p','no:cacheprovider','--co','--slow','-m','slow','-q','-o','addopts=','tests/test_known_truths.py'],capture_output=True,text=True).stdout if '::' not in out else out
slow={re.split(r'[\[@]',l.split('::')[1])[0] for l in out.splitlines() if '::' in l}
print(len(names),"can load one;", "slow tests named",len(slow)); S_=[n for n in names if n in slow]; print(len(S_),"of them slow"); print(*S_,sep='\n'); print("FAST:"); print(*[n for n in names if n not in slow],sep='\n')
open(sys.argv[1],'w').write('\n'.join('tests/test_known_truths.py::'+n for n in S_))
