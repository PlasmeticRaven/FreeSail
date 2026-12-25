"""Package 148's tip 8a4ad114, for the shared core. usage: s51.py <scene> [args]"""
import sys, io, json, pathlib, tempfile, copy
from freesail.api import sail_keys
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ui.server import Driver
from freesail.ui.console import Console
from freesail.world.knowledge import players_person
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
S={}
def scene(f): S[f.__name__]=f; return f
def enc(run=600,name="encounter"):
    sf=load_scenario(f"data/scenarios/{name}.yaml"); w=make_scenario_world(sf); begin(w,sf); w.run(run); return w
def flat(x,p="",o=None):
    o={} if o is None else o
    if isinstance(x,dict): [flat(y,p+"/"+str(k),o) for k,y in x.items()]
    elif isinstance(x,list): [flat(y,p+"/"+str(i),o) for i,y in enumerate(x)]
    else: o[p]=x
    return o
def whole(w): return flat(json.loads(json.dumps(w.save(),default=str)))
def him(w):
    p=players_person(w); n=p.needs; return dict(who=p.name,where=p.where,asleep=n and n.asleep,awake=n and round(n.awake_h,3))
def roads(w,tag=""):
    d=pathlib.Path(tempfile.mkdtemp()); a=him(w); out={}
    replay.save_to_file(w,d/"g.json")
    data=json.loads((d/"g.json").read_text())
    for road in ("checkpoint","transcript","acts"):
        try:
            if road=="checkpoint": g,r=replay.load_report(d/"g.json",ship_factory); words=r.words
            else: g=replay.replay(json.loads(json.dumps(data)),ship_factory,road=road); words=[f"{len(g.__dict__.get('replay_partings') or [])} partings"]
        except Exception as e: print("  ",tag,road,"STOPS",type(e).__name__,str(e)[:200]); continue
        same={h:w.hulls[h].log.digest()==g.hulls[h].log.digest() if h in g.hulls else "gone" for h in w.hulls}
        jb=lambda u:{(h,k):[(e.tick,e.kind,e.text) for e in j.entries] for h,x in u.hulls.items() for k,j in (getattr(x,"agent_journals",None) or {}).items()}
        A,B=whole(w),whole(g); df=[k for k in sorted(set(A)|set(B)) if A.get(k,"-")!=B.get(k,"-")]
        print("  ",tag,road,"| logs",same,"| journals",jb(w)==jb(g),"| him",him(g)==a or (him(g),"PLAY",a),"| save differs at",len(df),[(k,str(A.get(k,"-"))[:50],str(B.get(k,"-"))[:50]) for k in df[:4]],"|",[x[:200] for x in words if "written by" not in x])
        out[road]=g
    return out
@scene
def sleeper():
    from freesail.agents.seat import seat_player
    for tag,seat,line in (("an order for a made-up name",None,"chase the Qwerty"),("a guess",None,"chase the Renard"),("a key in the book, refused at the door",None,"KEY"),("seated, no deck: refused at the seat","officer","chase the Renard"),("seated, a key in the book","officer","KEY")):
        w=enc(); w.needs.listen(lambda *_:None)
        if seat: seat_player(w,seat,"browser")
        d=Driver(w); d.hold(); w.run(3600*2)
        e=d.submit("sleep"); w.run(60); b=him(w); v=next(v for v in w.vessels.vessels if v.name=="Renard")
        l=line if line!="KEY" else f'standing order "x": at sunset then chase {sail_keys.key_of(w,v.id)}'
        n=len(w.inputs); a=d.submit(l); print("==",tag,"| slept:",e.text[:50],b,"| said:",a.kind,a.text[:110],"| inputs written",[{k:(str(x)[:60]) for k,x in i.items()} for i in w.inputs[n:]],"| now",him(w))
        w.run(1800); roads(w)
        e=d.submit("how am i"); print("   how am i:",e.text[-150:].replace("\n"," ")); w.run(5); roads(w,"after")
@scene
def sleep2(which):
    from freesail.agents.seat import seat_player
    tag,seat,line=dict(key=("a key in the book, refused at the door",None,"KEY"),seat=("seated, no deck: refused at the seat","officer","chase the Renard"),seatmade=("seated, no deck, a made-up name","officer","set the royals"),seatkey=("seated, a key in the book","officer","KEY"))[which]
    w=enc(120); w.needs.listen(lambda *_:None)
    if seat: seat_player(w,seat,"browser")
    d=Driver(w); d.hold(); w.run(3700)
    e=d.submit("sleep"); w.run(60); b=him(w); v=next(v for v in w.vessels.vessels if v.name=="Renard")
    l=line if line!="KEY" else f'standing order "x": at sunset then chase {sail_keys.key_of(w,v.id)}'
    n=len(w.inputs); a=d.submit(l); print("==",tag,"| slept:",e.text[:50],b,"| said:",a.kind,a.text[:110],"| inputs written",[{k:(str(x)[:90]) for k,x in i.items()} for i in w.inputs[n:]],"| now",him(w),flush=True)
    w.run(600)
    d.submit("the people"); w.run(5)
    data=json.loads(json.dumps(w.save()))
    for road in ("transcript","acts"):
        g=replay.replay(copy.deepcopy(data),ship_factory,road=road); same=g.log.digest()==w.log.digest()
        print("  ",road,"log",same,"him",him(g),"PLAY",him(w),flush=True)
        if not same:
            A=[(e.tick,e.kind,e.text) for e in w.log.all()]; B=[(e.tick,e.kind,e.text) for e in g.log.all()]
            for x,y in zip(A,B):
                if x!=y:
                    i=next((i for i,(p,q) in enumerate(zip(x[2],y[2])) if p!=q),0); print("      play  ",x[:2],x[2][max(0,i-60):i+90]); print("      replay",y[:2],y[2][max(0,i-60):i+90]); break
    p=pathlib.Path(tempfile.mkdtemp())/"g.json"; p.write_text(json.dumps(data)); g,r=replay.load_report(p,ship_factory); print("   the loader says:",[x[:300] for x in r.words])
@scene
def sleep3(which):
    """he is woken by a line that is no order; (1) saved a minute on; (2) three hours on he asks how he is"""
    from freesail.agents.seat import seat_player
    seat,line=dict(key=(None,"KEY"),seat=("officer","chase the Renard"))[which]
    w=enc(120); w.needs.listen(lambda *_:None)
    if seat: seat_player(w,seat,"browser")
    d=Driver(w); d.hold(); w.run(3700); d.submit("sleep"); w.run(60); v=next(v for v in w.vessels.vessels if v.name=="Renard")
    a=d.submit(line if line!="KEY" else f'standing order "x": at sunset then chase {sail_keys.key_of(w,v.id)}'); w.run(60)
    for when in ("a minute on","three hours on"):
        if when!="a minute on": w.run(3*3600); d.submit("how am i"); w.run(5)
        data=json.loads(json.dumps(w.save())); p=pathlib.Path(tempfile.mkdtemp())/"g.json"; p.write_text(json.dumps(data)); g,r=replay.load_report(p,ship_factory)
        print("==",which,when,"| log same",g.log.digest()==w.log.digest(),"| replay",him(g),"| PLAY",him(w),"|",[x[:260] for x in r.words[1:]],flush=True)
        for u,n in ((w,"play"),(g,"replay")): print("    ",n,[e.text[-95:].replace("\n"," ") for e in u.log.all() if e.kind=="needs.answer"][-1:])
def seated(hull,make,name,lines,every=60):
    from freesail.agents import Harness, Reply, SamplingPolicy
    from freesail.agents.fake import Fake, call
    n={"n":0}
    def act(last,turns):
        if "tool_results" in last: return Reply()
        n["n"]+=1; k=n["n"]
        if k%2 or k//2>len(lines): return Reply(calls=(call("journal",note=f"{name} {k}"),))
        return Reply(calls=(call("submit_order",text=lines[k//2-1]),))
    h=Harness(hull,make(SamplingPolicy.in_lockstep(every,"urgent"),world=hull),Fake([act],loop=True)); h.model_name,h.door,h.save_fn=name,"runner",lambda *_:None; h.start(); return h
def guessing():
    from freesail.agents import agent as A
    w=enc(600); d=Driver(w); d.hold(); out=io.StringIO(); c=Console(w,out=out); r=next(v for v in w.vessels.vessels if v.name=="Renard")
    seated(w.first_hull,A.officer,"mO",["chase the Renard","make out the Renard","take a bearing of the Renard","chase the Qwerty","tell the captain: a sail"])
    for nm in ("master","lookout"):
        mk=getattr(A,nm,None)
        if mk: seated(w.first_hull,mk,"m"+nm,["take a bearing of the Renard","make out the Renard","hail the Renard: what ship","what is the bearing of the Renard"])
        else: print("no maker",nm)
    if r.crew is not None and r.crew.awake: seated(r.crew,A.captain,"mR",["chase the Amazon","make out the frigate","hail the Amazon: heave to"])
    said=[]
    for i,l in enumerate(("chase the Renard","hail the Renard: what ship is that?","take a bearing of the Renard",'standing order "x": every 3 minutes then chase the Renard',"chase the Qwerty",f"chase {r.id}","make out the cutter","you have the deck")):
        n=len(w.inputs); e=(d.submit(l) if i%2==0 else (c.handle_line(l),None)[1]); said.append((l,e and e.text[:70],[("not_had" in x) for x in w.inputs[n:]])); w.run(61)
    w.run(700); return w,said
@scene
def make(dst):
    w,said=guessing(); [print("  ",x) for x in said]; dst=pathlib.Path(dst); dst.mkdir(exist_ok=True); replay.save_to_file(w,dst/"g.json"); d=json.loads((dst/"g.json").read_text())
    print("inputs marked",sum("not_had" in e for e in d["inputs"]),"acts marked",sum("not_had" in (e.get("order") or {}) for e in d["station_acts"]),"orders in acts",sum("order" in e for e in d["station_acts"]),"by ship",sorted({str(e.get("ship")) for e in d["station_acts"]}))
    print("chases",[(e.tick,e.actor,e.text[:60]) for h in w.hulls.values() for e in h.log.of_kind("helm.set")][-6:]); (dst/"logs.json").write_text(json.dumps({h:[(e.tick,e.kind,e.text,str(e.actor)) for e in x.log.all()] for h,x in w.hulls.items()}|{"BOOKS":{h+"/"+k:[(e.tick,e.kind,e.text) for e in j.entries] for h,x in w.hulls.items() for k,j in (getattr(x,"agent_journals",None) or {}).items()}}))
@scene
def load(src):
    import shutil
    src=pathlib.Path(src); L=json.loads((src/"logs.json").read_text()); data=json.loads((src/"g.json").read_text())
    for road in ("checkpoint","replay","transcript","acts"):
        try:
            if road in("transcript","acts"): g=replay.replay(copy.deepcopy(data),ship_factory,road=road); words=["(forced)"]
            else:
                p=pathlib.Path(tempfile.mkdtemp())/"g.json"; shutil.copy(src/"g.json",p)
                if road=="checkpoint": shutil.copy(src/"g.checkpoint",p.with_suffix(".checkpoint"))
                g,r=replay.load_report(p,ship_factory); words=[f"{r.how} {getattr(r,'road','')}",*r.words]
        except Exception as e: print("==",road,"STOPS",type(e).__name__,str(e)[:600]); continue
        M=json.loads(json.dumps({h:[(e.tick,e.kind,e.text,str(e.actor)) for e in x.log.all()] for h,x in g.hulls.items()}|{"BOOKS":{h+"/"+k:[(e.tick,e.kind,e.text) for e in j.entries] for h,x in g.hulls.items() for k,j in (getattr(x,"agent_journals",None) or {}).items()}}))
        print("==",road,{k:L[k]==M.get(k) for k in L},"|",[x[:330] for x in words])
        for k in L:
            if k!="BOOKS" and L[k]!=M.get(k):
                print("    first other line in",k,next(((x,y) for x,y in zip(L[k],M.get(k) or [])  if x!=y),("lengths",len(L[k]),len(M.get(k) or []))))
        if g.clock.tick:
            q=pathlib.Path(tempfile.mkdtemp())/"h.json"; g.run(60); replay.save_to_file(g,q); d2=json.loads(q.read_text()); print("     saved again: inputs marked",sum("not_had" in e for e in d2["inputs"]),"acts marked",sum("not_had" in (e.get("order") or {}) for e in d2["station_acts"]),"loads the same",replay.load_report(q,ship_factory)[0].log.digest()==g.log.digest())
@scene
def make2(dst):
    """the trunk's own hole: a standing order entered before the ship comes; and a sleeping player's guess obeyed"""
    w=enc(300); w.needs.listen(lambda *_:None); d=Driver(w); d.hold(); print(d.submit('standing order "x": every 3 minutes then chase the Fly').text[:90])
    p=w.position; f=lambda x:"%d %.2f"%(int(abs(x)),(abs(x)%1)*60); print(w.world_order(f'ship: a merchant brig "Fly" of britain at {f(p.lat_deg-0.01)} N {f(p.lon_deg-0.01)} W, bound for Falmouth').text[:100]); w.run(500)
    d.submit('cancel standing order "x"'); w.run(3600); print(d.submit("sleep").text[:40]); w.run(60); print(d.submit("chase the Renard").text[:90]); w.run(300)
    print("chases",[(e.tick,e.actor,e.text[:50]) for e in w.log.of_kind("helm.set")][-5:]); dst=pathlib.Path(dst); dst.mkdir(exist_ok=True); replay.save_to_file(w,dst/"g.json"); (dst/"logs.json").write_text(json.dumps({h:[(e.tick,e.kind,e.text,str(e.actor)) for e in x.log.all()] for h,x in w.hulls.items()}|{"BOOKS":{}}))
if __name__=="__main__": S[sys.argv[1]](*sys.argv[2:])
