from lib import *
w=mk('cutter',(50.1502,-5.04666),9,0,90); w.run(5); q(w,'tow her with the boat','lay out the kedge to the N','call the boat alongside'); w.run(300); q(w,'lay out the kedge to the N'); w.run(1200); q(w,'heave in the kedge to 20 fathoms'); print(run(w,300)); log(w,0,'kedge|boat\.|afloat',n=200)
w=mk('frigate-36',(50.152,-5.045),13,1.0,90); w.run(5); q(w,'tow her with the boat'); w.run(600); log(w,0,'no_farther|points',n=300)
