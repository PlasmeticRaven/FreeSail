# spar50.py TREE MODE SHIP WIND SEEDS: a captain's passage with a spar gone (the tests' own), every brace whose side had changed by its turn, and how she did
import sys,os; S='SCRATCH'; t,mode,ship,wind,seeds=sys.argv[1:6]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import tests.test_mends_126 as T, freesail.orders.verbs as V
from collections import Counter
calls=[]; o=V.to_the_wind_now
def f(sh,p,y):
    r=p if mode=="off" else o(sh,p,y)
    if p.get("mode")=="to the wind" and p.get("tack")!=sh.dyn.tack: calls.append((p.get("tack"),sh.dyn.tack,"turned" if r is not p else "left","marked" if p.get("gone_about") else "-"))
    return r
V.to_the_wind_now=f
for s in map(int,seeds.split(',')):
    calls.clear(); g=T._spar_passage(ship,wind,s,"mine"); w=g["world"]
    print(t,mode,ship,wind,s,"made %.3f astern %d aback %d brought %s"%(g["made_good"],g["astern"],g["aback"],g["brought_to"]),dict(Counter(calls)),w.log.digest()[:10],flush=True)
