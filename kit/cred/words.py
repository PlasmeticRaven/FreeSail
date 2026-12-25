# python3 words.py TREE OUT : the schooner's day, every line of her log
import sys,json
tree,out=sys.argv[1:3]
sys.path[:0]=[tree,tree+"/tests"]
import importlib
m=importlib.import_module("tests.test_known_truths")
w=m.the_scenario_whole(m.GATE_6A_INTENT,m.GATE_6A_INTENT_HOURS,m.GATE_6A_INTENT_SAVE_TICK)
def log_of(x):
    for a in (x,)+tuple(x if isinstance(x,(tuple,list)) else ()):
        l=getattr(a,"log",None) or (a if hasattr(a,"digest") else None)
        if l is not None: return l
l=log_of(w)
json.dump({"digest":l.digest(),"lines":[[e.tick,str(e.severity),e.kind,e.text,str(e.actor),repr(e.data)] for e in l]},open(out,"w"))
print(tree,l.digest()[:16],len(l))
