# ruff: noqa
"""The first action, our officer of the watch a scripted model, fought and saved; every person hurt told in order. python fight.py when <seconds> | make <dir> <tick> ... | open <dir>
when: the ticks at which people are hurt. make: saved at each tick, sailed on fifteen minutes beside. A tick written 1234h is saved as asked for INSIDE the hit, between the count of the hurt and the draw of who. open: each by the checkpoint, the transcript and the acts, and sailed on."""
import sys, json, shutil, tempfile, traceback
from pathlib import Path
from freesail.agents import Fake, Reply, SamplingPolicy, call
from freesail.agents.agent import officer
from freesail.api.session import ship_factory
from freesail.combat import hits
from freesail.core import replay
from tests.test_replies_placed import first_action, seat, answer
ANOTHER={"name":"another","rules":"0"*16}; ON=900
HURT=[]; real=hits.hit_man; INSIDE=[]
def hit_man(ship,s,killed,rng,tick,how=""): HURT.append((tick,ship.name,s.id,s.name,"killed" if killed else "hurt")); return real(ship,s,killed,rng,tick,how)
hits.hit_man=hit_man
if hasattr(hits,"_draw_a_man"):
    draw=hits._draw_a_man
    def _draw(people,weights,lot):
        while INSIDE and INSIDE[0][0]<=NOW[0].clock.tick: _t,p=INSIDE.pop(0); replay.save_to_file(NOW[0],p); print("   asked inside the hit at tick",NOW[0].clock.tick)
        return draw(people,weights,lot)
    hits._draw_a_man=_draw
BELLS=lambda: Reply(calls=[call("stand_by",until="eight bells")])
NOW=[None]; WHICH=__import__("os").environ.get("FIGHT","first")
def frigates():
    """Two frigates six cables apart, ours at quarters, the French one crewed: all by orders of the game's, so that a replay gives them again."""
    from tests.test_captains import world_at
    w=world_at(49.6,-5.4,"data/ships/frigate-36.yaml"); w.submit("set plain sail"); w.submit("heave to"); w.submit("beat to quarters")
    w.world_order('ship: a frigate "Medusa" of France at 49 36.2 N 5 24 W, bound for Brest, intent: bound for Brest'); w.run(240)
    for o in("cast loose the guns","load with double shot","engage her to larboard","fire as they bear",): print("  ",o,"->",w.submit(o).text[:110])
    w.run(60); return w
def game():
    w=(frigates if WHICH=="frigates" else first_action)(); NOW[0]=w; HURT.clear(); from freesail.agents import Harness
    todo=["engage the frigate","load with double shot","aim at the hull"]
    def act(l,t):
        if "tool_results" in l: return Reply()
        return Reply(calls=[call("submit_order",text=todo.pop(0))]) if todo else BELLS()
    h=Harness(w,officer(SamplingPolicy.in_lockstep(120,"urgent"),world=w),Fake([act],loop=True),save=lambda *_:None); h.model_name,h.door="the fake","runner"; h.start(); return w
def people(w): return {str(k):sorted((s.id,str(getattr(s,"state","")),bool(s.fit)) for s in h.ship.extra["crew"].sailors) for k,h in w.hulls.items() if h.ship.extra.get("crew")}
def st(w): return {"logs":{str(k):h.log.digest()[:14] for k,h in w.hulls.items()},"people":people(w),"streams":{f"{k}:{n}":__import__("hashlib").sha256(str(h.rng.stream(n).getstate()).encode()).hexdigest()[:10] for k,h in w.hulls.items() for n in h.rng.stream_names()}}
norm=lambda x: json.loads(json.dumps(x))
def main():
    m=sys.argv[1]
    if m=="when":
        w=game(); w.run(int(sys.argv[2])); from collections import Counter
        c={}
        for t,s,_i,n,k in HURT: c.setdefault(t,[]).append((s,n,k))
        print(len(HURT),"hurt;",w.rng.stream_names()); print([(t,len(v),sorted({x[0] for x in v})) for t,v in c.items()][:90]); print({str(k):[e.text[:110] for e in h.log if "shot" in e.text or "gage" in e.text][:8] for k,h in w.hulls.items()}); print({str(k):h.ship.name for k,h in w.hulls.items()})
        return
    d=Path(sys.argv[2]); d.mkdir(exist_ok=True)
    if m=="make":
        w=game()
        for a in sorted(sys.argv[3:],key=lambda x:int(x.rstrip("h"))):
            t=int(a.rstrip("h")); p=d/f"{a}.json"
            if a.endswith("h"): INSIDE.append((t,p)); w.run(1+t-w.clock.tick if t>=w.clock.tick else 1)
            else: w.run(t-w.clock.tick); replay.save_to_file(w,p)
            while not p.exists(): w.run(1)
            s0=norm(st(w)); n=len(HURT); (d/f"{a}.was").write_text(json.dumps([w.clock.tick,s0,HURT[:]])); print(a,"saved at tick",w.clock.tick,"hurt so far",n,flush=True)
        end=w.clock.tick+ON; ws=None; w.run(ON); (d/"end.end").write_text(json.dumps([end,norm(st(w)),HURT])); print("fought to",end,"hurt",len(HURT))
        return
    end,s1,all_hurt=json.loads((d/"end.end").read_text())
    for f in sorted(d.glob("*.json")):
        t0,s0,h0=json.loads(f.with_suffix(".was").read_text())
        for road in("checkpoint","transcript","acts"):
            q=Path(tempfile.mkdtemp())/"g.json"; data=json.loads(f.read_text())
            if road=="acts": data|={"build":ANOTHER,"builds":[ANOTHER]}
            q.write_text(json.dumps(data)); road=="checkpoint" and shutil.copy(f.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
            HURT.clear()
            try:
                g,r=replay.load_report(q,ship_factory,replay_anyway=True); NOW[0]=g
                for q2 in g.hulls.values():
                    for hh in q2.agents.values(): hh.model=Fake([lambda l,t: Reply() if "tool_results" in l else BELLS()],loop=True); hh.save_fn=lambda *_:None
                b=norm(st(g)); inn=norm(HURT); g.run(end-g.clock.tick); c=norm(st(g)); al=norm(HURT)
                want=all_hurt if road!="checkpoint" else all_hurt[len(h0):]
                print(f"{f.stem:8} {road:10} {r.how}/{r.road} at the save:",{k:b[k]==s0[k] for k in s0},"| to the end:",{k:c[k]==s1[k] for k in s1},"| the hurt in their order:",al==want,len(al),flush=True)
                if b!=s0 or c!=s1: print("     says:"," ".join(r.words)[:900])
            except Exception as e: traceback.print_exc(limit=3)
if __name__=="__main__": main()
