# settle the four files that clash between the ships' join and step 9. settle.py ROOT VALUES.json   (rerunnable on a fresh merge)
import re,sys,json
root,vals=sys.argv[1],json.load(open(sys.argv[2],encoding="utf-8"))
B=re.compile(r"<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n",re.S)
def rd(p): return open(f"{root}/{p}",encoding="utf-8",newline="").read()
def wr(p,s):
    assert "<<<<<<<" not in s and ">>>>>>>" not in s,p
    open(f"{root}/{p}","w",encoding="utf-8",newline="").write(s)
def both(m,gap=""): return m[1]+gap+m[2]
# notes and the slow list: both sides' words, the ships' first
t=rd("docs/dev/TuningNotes.md"); t,n=B.subn(lambda m: both(m,"" if m[1].endswith("\n\n") or not m[1] or not m[2] else "\n"),t); wr("docs/dev/TuningNotes.md",t); print("TuningNotes",n)
t=rd("tests/conftest.py"); t,n=B.subn(both,t); wr("tests/conftest.py",t); print("conftest",n)
VAL=re.compile(r'^    "([0-9a-f]{16})"\n',re.M)
def joined(name,ind="    "):
    v=vals[name]; return "".join(f"{ind}# {l}\n" for l in v["why"])+f'{ind}"{v["digest"]}"\n'
def pin(name):
    def f(m):
        a,b=m[1],m[2]; va,vb=VAL.search(a),VAL.search(b); assert va and vb,name
        return VAL.sub("",a)+VAL.sub("",b)+joined(name)
    return f
def run(p,order):
    t=rd(p); it=iter(order); n=0
    def f(m):
        nonlocal n; n+=1; return next(it)(m)
    t=B.sub(f,t); assert n==len(order),(p,n); wr(p,t); print(p,n)
def stranger(m):
    b="".join(l for l in m[2].splitlines(True) if not l.startswith("TRIAL_STATION_STRANGER_DIGEST")); a=VAL.sub("",m[1]); assert a.endswith(")\n")
    return b+a[:-2]+joined("stranger")+")\n"
def lines(name,var,keep):
    def f(m):
        c="".join(l for s in (m[1],m[2]) for l in s.splitlines(True) if not re.match(r"[A-Z_]+ = ",l) and keep(l)); v=vals[name]
        return c+"".join(f"# {l}\n" for l in v["why"])+f'{var} = {v["n"]}\n'
    return f
run("tests/test_captain_trials.py",[stranger,lines("gale_lines","TRIAL_STATION_GALE_LINES",lambda l:True),pin("gale"),lines("lee_lines","TRIAL_STATION_LEE_SHORE_LINES",lambda l:"1ecbc08a61efb132" not in l),pin("thick")])
run("tests/test_known_truths.py",[pin("schooner"),pin("cruise"),pin("merchant"),pin("intent"),pin("fake")])
