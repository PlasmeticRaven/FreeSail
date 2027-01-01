"""V72: from half a cable and two cables off the nearest water of five fathoms, seaward of each mark. from a tree's root."""
from shot import *
N=datetime(1805,6,14,10,0)
for k,b in (("needles-cliff-light",225),("stiff-light",30),("scylla",330),("ischia-castle",90),("golden-farm",150)):
    f=CH.features[k]; r=next((d for d in range(20,1500,10) if (CH.depth_at(destination(f.position,b,d)) or 0)>9),None)
    for c,t in ((92,"half"),(370,"two")):
        w=world(destination(f.position,b,r+c),N); print(k,"water of 9 m from",r,"m; she",r+c,"m off it"); shot(w,f"{k}-{t}",f.position)
