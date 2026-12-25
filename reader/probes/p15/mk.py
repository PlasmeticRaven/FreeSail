from far import *
for d in (9000,13000,18000):
    w=world(pos=(37.0,-0.5)); put(w,"brig-sloop","france",at(w,130,d),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60); 
    for o in ("make her out","make out the sail"):
        e=w.submit(o); print(d,o,e.kind,e.text[:200])
    n=len(list(w.log)); w.run(300); print([(x.kind,x.text[:170]) for x in list(w.log)[n:] if x.kind.startswith("lookout")][:4])
