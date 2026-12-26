# ruff: noqa
"""Two games alike but for one thing: is the first written over, and what does its save hold that the second's has not? python unsaid.py"""
import sys, copy
sys.path.insert(0,sys.path[0])
from names import *
def pair(name,do):
    a,b=game("fill away"),game("fill away")
    try: said=do(a)
    except Exception as e: print(name,"NOT DONE",type(e).__name__,str(e)[:150]); return
    d=Path(tempfile.mkdtemp()); p=leaves(a,d,L); first=json.loads(p.read_text()); q=leaves(b,d,L); second=json.loads(q.read_text())
    diff=[k for k in first if first[k]!=second.get(k) and k not in("sail_salt",)]
    print(f"{name}: {'WRITTEN OVER' if p==q else 'two files'} | differ in {diff}",str(said)[:90],flush=True)
    if p==q:
        for k in diff:
            if k!="agents": print("     lost:",k,str(first[k])[:200],"| now",str(second.get(k))[:120])
        for x,y in zip(first["agents"],second["agents"]): print("     agent",{k:(str(x[k])[:60],str(y.get(k))[:60]) for k in x if x[k]!=y.get(k)})
pair("nothing at all",lambda w:"")
pair("the pencil",lambda w:mark(w,"kelp here"))
pair("a model reads by the door",lambda w:T.call(w,W,"look",{}) if "look" in getattr(T,"TOOLS",{}) else T.call(w,W,"readings",{}))
pair("a model asks for its notes",lambda w:T.call(w,W,"read_journal",{}))
pair("stand by",lambda w:T.call(w,W,"stand_by",{"until":"eight bells"}))
pair("paused",lambda w:w.agents[W].pause("a test"))
pair("a budget given",lambda w:setattr(w.agents[W],"budget_tokens",5))
def brief(w):
    from freesail.agents.director import DirectorBrief
    w.director_brief=DirectorBrief() ; return "a brief"
pair("the director's brief",brief)
def fol(w): w.world_order('ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth'); return w.follow("X")
pair("follow",fol)
