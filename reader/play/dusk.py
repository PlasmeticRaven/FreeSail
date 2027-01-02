import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
w=F.begin("fi")
def s(x): print(w.clock.tick,">",x,"->",w.submit(x).text[:160])
w.run(120); s("give chase to the frigate"); s("give chase to "+F.line(w,"Gloire")); 
for k in range(60):
    w.run(60)
    if k%10==0: print(w.clock.tick,F.truth(w))
for e in w.players.log:
    if e.kind.startswith("lookout") : print(e.tick,e.text[:150])
print("digest",w.players.log.digest()[:16])
for e in w.log:
    if "roadside" in e.kind or e.kind.startswith(("gun.","combat","colours")): print(e.tick,e.kind,e.text[:110])
