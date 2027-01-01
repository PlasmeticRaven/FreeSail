from lib import *
for o in ('recall the boat','boat alongside','call the boat back alongside','cast off the tow','hoist in the boat'):
    w=mk('cutter',(50.1502,-5.04666),9,0,90); w.run(5); w.submit('tow her with the boat'); q(w,o,n=170); w.run(300); e=w.submit('lay out the kedge to the N'); print('      kedge ->',e.kind,e.text[:110])
