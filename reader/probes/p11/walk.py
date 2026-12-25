# the walk itself, watched: python walk.py LABEL [plant]
import sys,time,json,os; sys.path[:0]=[".","tests"]
import tests.test_known_truths as T
from freesail import units
from freesail.world.geo import bearing_and_distance as bd, Position
import freesail.world.scenarios as SC
L,plant=sys.argv[1],(sys.argv[2] if len(sys.argv)>2 else "none")
box={}; real=SC.make_scenario_world
def mk(sf):
    w=real(sf); box["w"]=w; box["log"]=[]
    run=w.run; wo=w.world_order
    def order(t,*a,**k):
        e=wo(t,*a,**k)
        if t.startswith("ship: a lugger"):
            v=next(x for x in w.vessels.vessels if x.name=="Renard"); box["r"]=v; box["t0"]=w.clock.tick; print("PLACED",t,"| brain",v.brain,"goal",getattr(v,"goal",None),"nation",v.nation,"colours",getattr(v,"colours",None),"crew",v.crew,"| engagement keys",[k for k in vars(v) if "eng" in k or "fight" in k],flush=True)
            if "after" in box: box["after"](w,v)
        return e
    def go(n,*a,**k):
        if "r" not in box: return run(n,*a,**k)
        left=int(n)
        while left>0:
            q=min(60,left); run(q); left-=q; rv=next(v for v in w.vessels.vessels if v.name=="Raven"); r=box["r"]
            b,dist=bd(rv.position,r.position);
            box["near"]=dist<6*1852
            if "fights" in box:
                if dist<2.2*1852 and not r.done: box.setdefault("was",rv.brain.state); rv.brain.state="engaging"
                elif "was" in box: rv.brain.state=box.pop("was")
            box["log"].append((w.clock.tick,round(dist/1852,2),round(getattr(r,"heading_deg",0) or 0),rv.position.lat_deg,rv.position.lon_deg,r.position.lat_deg,r.position.lon_deg,r.state,rv.state))
    w.run=go; w.world_order=order; return w
SC.make_scenario_world=mk
exec(open(os.path.dirname(os.path.abspath(__file__))+"/plants.py").read())
t=time.time()
try: T.test_truth_7_200_the_tender_sent_to_plymouth_by_signal_lands_for_a_packet_and_hails_home(); r="PASSES"
except BaseException as e:
    import traceback; tb=traceback.extract_tb(e.__traceback__); r="FAILS %s line %s: %s"%(type(e).__name__,[f.lineno for f in tb if "test_known" in f.filename][-1],str(e)[:150])
print(L,plant,r,"%.0f s"%(time.time()-t))
g=box["log"]; w=box["w"]; m=min(g,key=lambda x:x[1]) if g else None
print("fights",box.get("fights"),"lugger",r_ if False else box["r"].damage if "r" in box else None,"struck",getattr(box.get("r"),"struck",None),"raven",rv_.damage if (rv_:=next(v for v in w.vessels.vessels if v.name=="Raven")) else None);print("closest",m,"heads",sorted({x[2] for x in g if x[1]<6}),"states",{x[7] for x in g},{x[8] for x in g})
rv=next(v for v in w.vessels.vessels if v.name=="Raven")
for e in rv.crew.log:
    if e.tick>=box.get("t0",1e9) and ("lugger" in e.text.lower() or "sail" in e.text.lower() and "lookout" in e.kind or "engag" in e.kind or "gun" in e.kind or "prize" in e.kind): print("  RAVEN",e.tick,e.kind,e.text[:170])
for e in w.log:
    if e.tick>=box.get("t0",1e9) and ("lugger" in e.text.lower() or "Renard" in e.text): print("  AMAZON",e.tick,e.kind,e.text[:170])
print("tail digest raven",rv.crew.log.digest()[:12],"amazon",w.log.digest()[:12])
json.dump(g,open(os.path.dirname(os.path.abspath(__file__))+"/%s-%s.json"%(L,plant),"w"))
