"""Saves with men out of their ship, made on the tree it is run in: bundle_make.py DIR. And read there an hour on. bundle_make.py DIR read: opened here by the three roads."""
import os,sys,json,collections; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import fight as F
from hands import heads,count,named,crew,replay
from beside_of import beside,COMPANY
from freesail.api.session import ship_factory
D=sys.argv[1]; os.makedirs(D,exist_ok=True)
def books(w): 
    c=collections.Counter()
    for h in w.hulls.values():
        if ":" in str(h.id): continue
        for x in getattr(crew(h),"sailors",()): c[(str(h.id),getattr(x,"books","") or "-")]+=1
    return sorted([list(k),v] for k,v in c.items())
def state(w):
    c,n,two=count(w); return dict(tick=w.clock.tick,heads=c,all=n,twice=len(two),named=sorted([list(map(str,k)),v] for k,v in named(w).items()),prize=w.submit("the prize").text[:220],prisoners=w.submit("the prisoners").text[:160],boat=w.submit("the boat").text[:160],where=w.submit("where am I").text[:120],ours=[x for x in w.submit("the people").text.split(". ") if "hands of" in x],followed=str(w.followed))
def prize(w): return w.world_order('ship "Fly": a prize of the Amazon').text[:140]
def P(kind="a merchant brig",nat="France",nm="Fly"): return beside(kind,nm,nat)[0]
CASES={
"errand":lambda:(P("a frigate","Britain","Juno"),["send the boat to the Juno with the boatswain and the gunner"],300),
"fetch":lambda:(P("a frigate","Britain","Juno"),["send the boat to the Juno with Mr Pascoe",2600,"send the boat to the Juno for Mr Pascoe"],650),
"ashore":lambda:(P("a frigate","Britain","Juno"),["send the boat ashore with the purser"],2600),
"captain":lambda:(P("a frigate","Britain","Juno"),["go to the launch","give way","pull for SE"],200),
"visit":lambda:(P("a frigate","Britain","Juno"),["send the boat to the Juno with the captain"],900),
"prize":lambda:(P(),[("w",'ship "Fly": a prize of the Amazon')],1800),
"prizeboat":lambda:(P(),[("w",'ship "Fly": a prize of the Amazon'),900,"send the boat to the Fly with Mr Russell"],200),
"prisoners":lambda:(P(),[("w",'ship "Fly": a prize of the Amazon'),900,"take the prisoners aboard"],500),
"lent":lambda:(P("a frigate","Britain","Juno"),[("w",COMPANY.format("Juno")),"send the boat to the Juno with thirty hands"],1400),
"taken":lambda:(P("a frigate","Britain","Juno"),[("w",COMPANY.format("Juno")),"send the boat to the Juno for thirty hands"],1400),
"prizelent":lambda:(P(),[("w",'ship "Fly": a prize of the Amazon'),900,"send the boat to the Fly with ten hands"],200),
}
if len(sys.argv)<3 or sys.argv[2]!="read":
    out={}
    for n in (sys.argv[2].split(",") if len(sys.argv)>2 else CASES):
        w,o,sec=CASES[n](); said=[]
        for t in o:
            if isinstance(t,int): w.run(t); continue
            e=w.world_order(t[1]) if isinstance(t,tuple) else w.submit(t); said.append(("REFUSED " if "ot carried out" in e.text else "")+e.text[:130])
        w.run(sec); p=f"{D}/{n}.json"; replay.save_to_file(w,p); dig=w.log.digest()[:16]; a=state(w); w,_=replay.load_report(p,ship_factory); w.run(3600); b=state(w); out[n]=dict(said=said,now=a,hour=b,digest=dig); print("==",n,said); print("    ",a["heads"],a["prize"][:100],"|",a["boat"]); print("     an hour on",b["heads"],b["prize"][:100],"|",b["boat"]); sys.stdout.flush()
    json.dump(out,open(D+"/index.js","w"))
else:
    I=json.load(open(D+"/index.js"))
    def cmp(a,b): return {k:(a[k],b[k]) for k in a if json.dumps(a[k])!=json.dumps(b[k])}
    for n,x in I.items():
        if len(sys.argv)>3 and n not in sys.argv[3:]: continue
        print("==",n,x["said"][-1][:80])
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try:
                if road=="checkpoint": w,r=replay.load_report(f"{D}/{n}.json",ship_factory); how=r.how
                else: w=replay.replay(replay.load_file(f"{D}/{n}.json"),ship_factory,road=road); how=road
            except Exception as e: print("   ",road,type(e).__name__,str(e)[:200]); continue
            same=w.log.digest()[:16]==x["digest"]; d=cmp(x["now"],state(w)); bk=books(w); w.run(3600); h=state(w); e=cmp(x["hour"],h)
            print("   ",how,"log same" if same else "LOG PARTS","| now differs:",str(d)[:600] or "-","| an hour on differs:",str(e)[:600] or "-","| books",[b for b in bk if b[0][1]!="-"],"| hour: twice",h["twice"],"all",h["all"]); sys.stdout.flush()
