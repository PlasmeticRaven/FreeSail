# A file not understood is let be, read at 0c9b3c4b

The delta 31e59458..0c9b3c4b, the doors' side, with 0335b5bfd beside it. Python 3.11, Linux, stand-ins only.

**PASS by 0c9b3c4b. No must, no should.**

- **(a) My case is closed** (tried). Twenty odd files already of the name, against six ways of leaving by the real bridge and desk (`stand_down`, `opt_out`, for good, the token, the door closed, the owner's order): 120 leavings. In every one the model is released and told its ordinary words, nothing is raised, "-2" is said and written and holds the game of the digest said, and the odd file is byte for byte as it was. Among the twenty: the two of VERDICT-41, a file nested 200,000 deep and a good save with such a nest in it, an empty one, `null`, bytes of nothing, UTF-16, a cut one, ships that are none, a number of 5,000 figures, a later build's key, and a FOLDER of the name, at which 0335b5bfd itself raises.
  The spoiling of VERDICT-41 again: of 4,160 saves with one value put wrong and 3,000 with one letter, none raises.
- **(b) Nothing that was right is broken** (tried). All my scenes of VERDICT-41 (the six ways with another's game there; alone; two leaving at one tick; a relief, orders and a new ship between; another ship's station; a loaded game's own station; the middle of a second and one that breaks; a stopped clock; a disk that refuses, with the same error) say and write at 0c9b3c4b what they did at 31e59458, line for line.

What ran: `test_own_save_names`, `test_leaving_in_a_broken_second`, `test_agent_api`: 120 passed.

**Not checked:** the rulings of what a save holds, and whether the same game is told rightly (the other reader's); Windows.

## The probe (over `f1.py`, in VERDICT-41)

```python
# odd files already of the name, and each way a model leaves
from f1 import *
import copy,shutil; OK={}
t0=folder(); A,a=game(t0,ORD[0]); a["officer"].serve("stand_down",{"note":"x"}); D=json.loads((t0/"saves/freesail-seed7-tick60.json").read_text())
def j(f): d=copy.deepcopy(D); f(d); return json.dumps(d).encode()
class Two(dict): pass
ODD={"an empty mark":j(lambda d:(d.pop("log_end"),d.__setitem__("log_marks",[[]]))),"endless lines":j(lambda d:d.__setitem__("log_end",{"lines":float("inf"),"digest":"x"})),"nested 200000 deep":b"["*200000,"deep inside a good save":json.dumps(D).encode()[:-1]+b',"x":'+b"["*100000+b"]"*100000+b"}",
"empty":b"","null":b"null","a list":b"[]","bytes of nothing":bytes(range(256))*20,"utf-16":json.dumps(D).encode("utf-16"),"cut":json.dumps(D).encode()[:-300],"lines a list":j(lambda d:d.__setitem__("log_end",{"lines":[1],"digest":"x"})),"lines below nought":j(lambda d:d["log_end"].__setitem__("lines",-5)),"a number of 5000 figures":json.dumps(D).encode().replace(b'"end_tick": 60',b'"end_tick": '+b"9"*5000),"ships that are none":j(lambda d:d.__setitem__("hulls",[None,{"id":[1]},{}])),"agents words":j(lambda d:d.__setitem__("agents","abc")),"journals a list":j(lambda d:d.__setitem__("agent_journals",[1,2])),"a key of a later build":j(lambda d:d.__setitem__("zz",1)),"marks a number":j(lambda d:(d.pop("log_end"),d.__setitem__("log_marks",7))),"no digest":j(lambda d:d.__setitem__("log_end",{})),"a folder":None}
import collections; tally=collections.Counter()
for o,b in ODD.items():
    for k,f in WAYS.items():
        t=folder(); A,a=game(t,ORD[0]); s=t/"saves"; s.mkdir(exist_ok=True); p=s/"freesail-seed7-tick60.json"
        if b is None: p.mkdir()
        else: p.write_bytes(b)
        try: r=clean(f(A,a),t)[:300]
        except BaseException as e: r="RAISED "+type(e).__name__+" "+str(e)[:60]
        same=p.is_dir() if b is None else p.read_bytes()==b; h=A.world.agents[OF].agent.state; ok=[true(A,t)] if not r.startswith("RAISED") and hasattr(replay,"own_save_path") else "-"
        tally[(h,"raised" if r.startswith("RAISED") else "told",len(told(A,t)),"odd file kept" if same else "odd file gone",str(ok))]+=1
        if k not in OK: OK[k]=r
        if r!=OK[k]: line("   DIFFERS",o,"|",k,"|",r[:160])
line(len(ODD)*len(WAYS),"leavings"); [line("  ",n,x) for x,n in tally.items()]
```
