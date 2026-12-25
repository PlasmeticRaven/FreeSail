"""dispatches-falmouth: the smack Friendship's own log and way, hours A to B. cwd = tree. frnd.py A B [name] [scenario]"""
import sys,os; sys.path.insert(0,os.getcwd())
sys.path.insert(0,"/scratch"); import freesail.world.captains as C
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
A,B=float(sys.argv[1]),float(sys.argv[2]); who=sys.argv[3] if len(sys.argv)>3 else "Friendship"; sc=sys.argv[4] if len(sys.argv)>4 else "dispatches-falmouth"
if os.environ.get("ACCTFIX"):
    import acctfix; acctfix.install()
sf=load_scenario(f"data/scenarios/{sc}.yaml"); w=make_scenario_world(sf); begin(w,sf); n={}
w.run(int(A*3600)); 
hh=lambda t:f"{t/3600:.2f}"
last=None
while w.clock.tick<B*3600:
    w.run(60); v=next((v for v in w.sea_vessels.vessels if v.name==who),None)
    h=next((h for h in w.hulls.values() if h.ship.name==who),None)
    if v is None: print("gone"); break
    if h is not None:
        L=[x for x in h.log[n.get(h.id,0):]]; 
        if h.id not in n: L=L[-6:]
        n[h.id]=len(h.log)
        for x in L:
            if x.kind.split(".")[0] in ("captain","order","ship","helm","lookout","standing","port","pilot","reckoning"): print("   ",hh(x.tick),x.kind,x.text[:260])
    if w.clock.tick%600==0 or v.detail!=last:
        p=h.position if h is not None else v.position; d=w.chart.depth_at(p); b=v.brain; cap=getattr(h,"captain",None) if h else None
        print(hh(w.clock.tick),v.detail,C.plain_position(p),None if d is None else round(d,1),getattr(cap or b,"state",None),"|",getattr(getattr(cap or b,"intent",None),"words",None),"|",[(q[0],C.plain_position(q[1]) if len(q)>1 and hasattr(q[1],'lat_deg') else None) for q in (v.plan or [])][:4],flush=True)
    last=v.detail
