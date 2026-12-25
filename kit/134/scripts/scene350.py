"""Fault 350's scene: an errand given while she is still coming to an anchor. scene350.py [SECONDS after the order]"""
import sys, os; sys.path[:0]=[os.getcwd()]
wait=int(sys.argv[1]) if len(sys.argv)>1 else 60
sys.argv=["x","now","none","270"]
src=open("/scratch/chan.py").read().split("n0=len(w.log)")[0].replace('out = way.endswith("out")','out = True').replace('else: w.captain.set_intent("bound for Brest" if mode else "")','else: w.captain.set_intent("bound for Brest")').replace("w.run(2400)",f"w.run({wait})")
exec(src)
g=w.clock.tick; seen=len(w.log); last=None
print("errand given at",g,"at anchor",bool(w.at_anchor),"state",w.captain.state)
while w.clock.tick<6*3600:
    w.run(60); s=(w.captain.state,bool(w.at_anchor))
    if s!=last: print(w.clock.tick,s,w.captain.intent and w.captain.intent.words); last=s
for e in w.log:
    if e.kind in("captain.state","captain.plan","ship.anchored","ship.brought_up","ship.under_way","order.rejected") or "anchor" in e.text and e.kind.startswith("order"): print("  ",e.tick,e.kind,e.text[:170])
