import sys; src=open("/scratch/p147/f359/malo.py").read().split("A=Position")[0]; exec(src)
A=Position(48.64532,-2.04358); T0,T1=int(sys.argv[7]),int(sys.argv[8]); w.run(T0); n=len(w.log); 
while w.clock.tick<T1:
    w.run(60); 
    for e in list(w.log)[n:]:
        if not e.kind.startswith(("ship.leeway","helm.steady","yard","evolution.waiting","evolution.belayed","work","lookout","sail")): print(tag,e.tick,round(bd(w.position,A)[1]),e.kind,e.text[:200])
    n=len(w.log)
