# ruff: noqa
"""A director's seat held through a command-line door, in a game saved and opened by each road; saved from there, and opened again. python seat.py <claude|codex|none> [driver|player|model ...]
The harbour's refusal is stood aside by a stand-in that starts nothing and counts whether it is asked to."""
import sys, json, tempfile
from pathlib import Path
from freesail.agents import director as D, call, Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_director import SEATED, directed, granted, seat_director, seat_captain
via=sys.argv[1]; ANOTHER={"name":"another","rules":"0"*16}
class Doors:
    def __init__(s): s.asked=[]
    def codex_seat_refusal(s): return None
    def claude_seat_refusal(s): return None
    def callable_models(s): return {SEATED:1}
    def api_model(s): return SEATED
    def __getattr__(s,n):
        if n.startswith("__"): raise AttributeError(n)
        def f(*a,**k): s.asked.append(n)
        return f
def order(who,n=20): return f"seat: {SEATED} as {who} for {n} samples"+("" if via=="none" else f" via {via}")+", within an hour"
def game(road):
    w=granted(directed(),Path(tempfile.mkdtemp())); w.consent_records_dir=str(w.consent_records_dir); doors=Doors(); D.set_seat_doors(w,doors)
    said=[]
    if road=="model":
        todo=[[order("lookout")],["unseat: lookout",order("master",9)]]
        def act(last,turns):
            if "tool_results" in last: said.append(str(last["tool_results"])[:160]); return Reply()
            return Reply(calls=[call("world_order",text=t) for t in todo.pop(0)]) if todo else Reply()
        seat_director(w,[act])
    c=seat_captain(w,["heave the log"]); w.run(120)
    for i,t in enumerate((order("lookout"),"unseat: lookout",order("master",9))):
        if road=="driver": e=w.world_order(t,"the director"); said.append(e.text[:90])
        if road=="player": said.append(D.direct(w,t,by="the player",road=D.INPUT)[:90])
        if i<2: w.submit("heave the lead")
    w.run(900); return w,said,doors
def inp(w): return [next(k for k in e if k not in("tick","actor","source","by","ship")) for e in w.inputs]
def state(w): return (w.director_seats,[dict(e) for e in w.inputs],getattr(w,"director_seats_made",None),[h.log.digest() for h in w.hulls.values()],[e.text for e in D.log_of(w).entries])
def opened(p,road):
    d=json.loads(p.read_text()); q=Path(tempfile.mkdtemp())/"g.json"
    if road=="acts": d|={"build":ANOTHER,"builds":[ANOTHER]}
    q.write_text(json.dumps(d))
    if road=="checkpoint": q.with_suffix(".checkpoint").write_bytes(p.with_suffix(".checkpoint").read_bytes())
    return replay.load_report(q,ship_factory)
if __name__=="__main__":
  for r in sys.argv[2:] or ("driver","player","model"):
      try:
          w,said,doors=game(r); print("==",via,"by the",r,"|",said[:4]); print("   seats",w.director_seats,"\n   inputs",inp(w),"| door entries",[e["seat_door"] for e in w.inputs if "seat_door" in e])
          p=Path(tempfile.mkdtemp())/"a.json"; replay.save_to_file(w,p); s0=state(w); w.run(600); s1=state(w)
          for road in("checkpoint","transcript","acts"):
              g,rep=opened(p,road); same=[a==b for a,b in zip(state(g),s0)]; q=Path(tempfile.mkdtemp())/"b.json"; replay.save_to_file(g,q); again,_=opened(q,road); t=[a==b for a,b in zip(state(again),s0)]; g.run(600); u=[a==b for a,b in zip(state(g),s1)]
              print(f"   {road:10} {rep.how}/{rep.road} {str(rep.checkpoint)[:260]} (seats, inputs, number, logs, director's log): opened {same} saved again {t} sailed on {u}",[x[:150] for x in rep.words if "parted" in x],flush=True)
              if not all(same): print("      inputs there:",inp(g))
          print("   the doors were asked to do:",doors.asked)
      except Exception: import traceback; traceback.print_exc()
