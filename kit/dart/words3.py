# python3 words2.py TREE OUT merchant|fake
import sys,json
tree,out,which=sys.argv[1:4]
sys.path[:0]=[tree,tree+"/tests"]
import importlib
m=importlib.import_module("tests.test_known_truths")
if which=="merchant": w=m.the_scenario_whole(m.GATE_5C_MERCHANT,m.GATE_5C_MERCHANT_HOURS,m.GATE_5C_MERCHANT_SAVE_TICK)[0]
elif which=="fake": w=m.the_passage_under_the_fake_captain(m.GATE_5C_MERCHANT,m.GATE_5C_MERCHANT_HOURS,m.GATE_6A_FAKE_CAPTAIN_ORDERS)[0]
else: w=m.the_passage(m.GATE_5B_PASSAGE,m.GATE_5B_HOURS)[0]
l=w.log; p=w.position; d=w.ship.dyn
json.dump({"digest":l.digest(),"end":[repr(p.lat_deg),repr(p.lon_deg),repr(float(d.heading)),repr(float(d.u))],"lines":[[e.tick,str(e.severity),e.kind,e.text,str(e.actor),repr(e.data)] for e in l]},open(out,"w"))
print(which,tree,l.digest()[:16],len(l))
