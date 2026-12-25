"""First legs of every ship's plan at a scenario's beginning, old beside new (fault 287 a)."""
import sys,os; sys.path.insert(0,os.getcwd())
import glob,dataclasses
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance as bd
from freesail import units
import freesail.world.captains as C
CAB=units.CABLE/1852.0
MARK="50 08.5 N 5 01.5 W"
def hits(w,a,b): return [(f.name,round(o)) for f,o,x in w.chart.line_passes(a,b,units.CABLE) if x]
def mend(P,w,intent,start,departing,legs,always):
    """the plan with (a): a ship under way in a port's water given its track out"""
    if departing or not legs or P.found_arrived: return legs
    port=P.port_of_the_water(start)
    first=next((l for l in legs if l.kind!="out"),None)
    bad=first is not None and bool(hits(w,start,first.position))
    if port is not None and port.id!=intent.destination and (bad or always):
        water=bd(port.anchorage.position,port.outer_road.position)[1]+1852
        run=[l for l in P._port_track(port,"to_sea") if l.kind!="anchorage" and bd(port.anchorage.position,l.position)[1]<=water]
        # marks ahead of her: nearer the outer road than she is
        o=port.outer_road.position
        run=[l for l in run if bd(l.position,o)[1]<bd(start,o)[1]-1]
        for n in range(1,len(run)+1):
            ahead=[dataclasses.replace(l,kind="to",reached_nm=0.2) for l in run[:n]]
            rest=P.legs_for(intent,ahead[-1].position,"",None)
            nxt=next((l for l in rest if l.kind!="out"),None)
            pts=[start,*(l.position for l in ahead)]
            if any(hits(w,a,b) for a,b in zip(pts,pts[1:])): continue
            if nxt is not None and hits(w,ahead[-1].position,nxt.position): continue
            return ahead+rest
    return legs
def ships(w):
    c=getattr(w,"captain",None)
    if c is not None and getattr(c,"intent",None) is not None: yield "player",c.intent,w.position,c._departing,c._berth_figures()
    for v in list(w.sea_vessels.vessels):
        b=getattr(v,"brain",None); i=getattr(b,"intent",None) if b is not None else None
        if i is None: continue
        dep=b._departing if hasattr(b,"_lying_at") and b._departing and b._lying_at(b._departing) else getattr(b,"_departing","") if not hasattr(b,"_lying_at") else ""
        yield getattr(v,"name","?"),i,v.position,dep,(b._berth_figures() if hasattr(b,"_berth_figures") else None)
for path in sorted(glob.glob("data/scenarios/*.yaml")) if len(sys.argv)<2 else [f"data/scenarios/{k}.yaml" for k in sys.argv[1:]]:
    k=os.path.basename(path)[:-5]
    try:
        sf=load_scenario(path); w=make_scenario_world(sf,seed=getattr(sf,"seed",1) or 1); begin(w,sf)
    except Exception as e: print(k,"NOT BUILT",type(e).__name__,str(e)[:90]); continue
    if getattr(w,"chart",None) is None: print(k,"no chart"); continue
    P=C.Planner(w); n=0; out=[]
    fal=P._port("falmouth"); keep=dict(fal.tracks) if fal is not None else None
    for name,i,at,dep,fig in ships(w):
        if at is None or i.kind==C.FREE: continue
        n+=1
        try: old=P.legs_for(i,at,dep,fig)
        except Exception as e: out.append(f"{name}: no plan {str(e)[:60]}"); continue
        f0=next((l for l in old if l.kind!="out"),None)
        h=hits(w,at,f0.position) if f0 is not None else []
        if fal is not None: fal.tracks={**keep,"to_sea":[MARK,*keep["to_sea"]],"in":[MARK,*keep["in"]]}
        try:
            base=P.legs_for(i,at,dep,fig); r=[mend(P,w,i,at,dep,base,x) for x in (False,True)]
        finally:
            if fal is not None: fal.tracks=keep
        def fl(ls):
            l=next((l for l in ls if l.kind!="out"),None); return l.words if l else None
        ins=any(l.words==MARK or C.plain_position(l.position)==MARK for l in base)
        if h or fl(r[0])!=fl(old) or fl(r[1])!=fl(old) or ins:
            out.append(f"   {name} | {i.words[:50]} | dep {dep or '-'} water {(P.port_of_the_water(at) or type('x',(),dict(id='-'))).id} | first old {fl(old)} crosses {h} | where bad {fl(r[0])} | always {fl(r[1])} | mark in her later legs {ins}")
    print(k,"ships",n); [print(x) for x in out]
    sys.stdout.flush()
