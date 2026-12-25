import sys; sys.path.insert(0,"."); sys.path.insert(0,"tests")
import test_business as T
w=T.world_with("on"); 
v=T._put_far(w,"merchant brig","Two Brothers",{"lat_deg":49.9,"lon_deg":-5.2},"bound for Plymouth")
v=T._put_far(w,"brig-sloop","Fly",{"lat_deg":49.9,"lon_deg":-5.4},"bound for Plymouth")
w.world_order('person: make "Mr Veale", a clerk, aboard')
F=['ship "Two Brothers": in ordinary at {}','ship "Two Brothers": intent bound for {}','ship "Fly": intent blockade {}',
 'convoy: 2 merchantmen under a brig-sloop from {} for Falmouth','convoy: 2 merchantmen under a brig-sloop from Falmouth for {}',
 'message: at {} from the Prefect: "Come."','message: by a cutter from {} from the Admiral: "Come."',
 'port {}: closed to france','port {}: price of tin 100','port {}: the court condemns the Fly',
 'person: make "Mr Gill", a merchant, ashore at {}','person: "Mr Veale" leaves the ship at {}','person: Mr Veale leaves the ship at {}',
 'thing: make a brass box, ashore at {}','ship: a merchant brig of {} "Ann" 5 miles to the south, bound for {}',
 'squadron: "the Trade" make convoy of the Two Brothers under the Fly, bound for {}']
F+=['captain: intent bound for {}','ship "Two Brothers": shape a course for {}','ship: a merchant brig "Ann {}" of Britain at 49 45 N 5 30 W, bound for {}','squadron: "the Trade {}" of Britain under the Fly with Two Brothers, bound for {}','aboard: make "a brass box", ashore at {}','ship: a merchant brig "Bet" of {} at 49 45 N 5 30 W, bound for Plymouth']
O=['shape a course for {}','what is the distance to {}','bound for {}','captain: intent bound for {}','ship "Two Brothers": shape a course for {}', 'carry this letter to {}']
names=T.ODD_NAMES[1:]+["the Goletta, the road of Tunis"]
for f in F+O:
    s=set()
    for n in names:
        words=f.replace("{}",n)
        try:
            e=(w.world_order if f in F else w.submit)(words)
            s.add((e.kind, (e.text)[:110]) if n==names[0] else (e.kind,))
        except Exception as x:
            s.add(("RAISED",n,type(x).__name__,str(x)[:90]))
    print(f,"\n    ",s)
from freesail.api.readings import truth_ports
for n in names: truth_ports(w,n)
b=w.business
print("ran", w.run(60), w.clock.tick)
