# ruff: noqa
"""Two games of one seed that stand a station down in one second: how many files, and what each opens as, by the checkpoint and by the replay. python names.py [scene ...]
On a tree without `own_save_path` the name is the game's, and the second is written over the first."""
import sys, json, gzip, shutil, tempfile
from pathlib import Path
from types import SimpleNamespace
from freesail.agents import remote, tools as T
from freesail.agents.fake import Fake
from freesail.agents.harness import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_crews import hove_to_world
from tests.test_ship_lost_in_the_replay import _held_by
W,L="officer of the watch","watcher"
def game(order="",run=60,models=("a model","another"),consort=None):
    w=hove_to_world()
    if consort is not None:
        for o in ('ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth','ship "X": intent bound for Falmouth'): w.world_order(o)
        w.run(61)
    for s,m in zip((W,L),models): _held_by(w,s,m)
    if order: w.submit(order)
    if consort: print("    aboard the X:",w.vessels.find("X").crew.submit(consort).text[:60])
    w.run(run); return w
def leaves(w,d,s=W):
    seat=SimpleNamespace(saves=[]); said=[]; w.agents[s].save_fn=remote.Desk._saver(SimpleNamespace(saves_dir=d,say=said.append),seat); T.call(w,s,"stand_down",{"note":"Off."})
    return Path(seat.saves[0])
def logs(w): return [h.log.digest()[:8] for h in w.hulls.values()]
def opens(p,w,extra=lambda g:""):
    out=[]
    for road in("checkpoint","replay"):
        q=Path(tempfile.mkdtemp())/p.name; shutil.copy(p,q)
        if road=="checkpoint": shutil.copy(p.with_suffix(".checkpoint"),q.with_suffix(".checkpoint"))
        g,r=replay.load_report(q,ship_factory); out.append((r.how,"its own logs" if logs(g)==logs(w) else "ANOTHER'S LOGS",extra(g)))
    return out
def two(name,a,b,extra=lambda g:"",sa=W,sb=W):
    d=Path(tempfile.mkdtemp()); p=leaves(a,d,sa); la=extra(a); q=leaves(b,d,sb)
    print(name,"|",sorted(x.name for x in d.iterdir()),"| one file" if p==q else "| two"); 
    if p!=q:
        for x,g in((p,a),(q,b)): print("   ",x.name,opens(x,g,extra))
        c=Path(tempfile.mkdtemp())/"x.json"; shutil.copy(q,c); shutil.copy(p.with_suffix(".checkpoint"),c.with_suffix(".checkpoint")); g,r=replay.load_report(c,ship_factory); print("    the second's save beside the first's checkpoint:",r.how,"|",str(r.checkpoint)[:70])
    else: print("    the first game had",repr(la),"; the file there now opens with",opens(q,b,extra))
    return d
def mark(w,words): w.chart_marks=[*w.chart_marks,{"id":1,"kind":"note","lat":49.5,"lon":-5.4,"text":words}]
marks=lambda g:[m.get("text") for m in g.chart_marks]
who=lambda g:[h.model_name for h in g.agents.values()]
S={}
def scene(f): S[f.__name__]=f; return f
@scene
def orders(): two("orders",game("fill away"),game("beat to quarters"))
@scene
def consort(): two("an order aboard the consort alone",game(consort="heave the lead"),game(consort="heave the log"))
@scene
def pencil():
    a,b=game("fill away"),game("fill away"); mark(a,"kelp here"); two("alike but for the pencil on the chart of the first",a,b,marks)
@scene
def pencil2():
    d=Path(tempfile.mkdtemp()); p=leaves(game("fill away"),d); a,_=replay.load_report(p,ship_factory); mark(a,"kelp here"); a.agents[L]; q=leaves(a,d,L); g,_=replay.load_report(p,ship_factory); print("taken up, a mark pencilled, left at once: same file",p==q,marks(g))
@scene
def models(): two("alike but for which model has each station, none having said a word",game(models=("model one","m")),game(models=("model two","m")),who)
@scene
def same():
    w=game("fill away"); d=Path(tempfile.mkdtemp()); p=leaves(w,d); q=leaves(w,d,L); print("one game, two stations leave:",sorted(x.name for x in d.iterdir()),opens(q,w))
@scene
def again():
    d=Path(tempfile.mkdtemp()); p=leaves(game("fill away"),d)
    for road in("checkpoint","replay"):
        for k in range(2):
            if road=="replay": p.with_suffix(".checkpoint").unlink(missing_ok=True)
            g,r=replay.load_report(p,ship_factory)
            s=L if g.agents[L].agent.state!="released" else W
            if g.agents[s].agent.released: g.agents[s].reseat(Fake([Reply()],loop=True),identity="another",door="runner")
            leaves(g,d,s); print("  taken up by the",r.how,"and left at once:",sorted(x.name for x in d.iterdir()))
if __name__=="__main__":
    for n in sys.argv[1:] or S:
        print("==",n)
        try: S[n]()
        except Exception as e: import traceback; traceback.print_exc()
