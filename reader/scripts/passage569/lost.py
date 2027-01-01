from batch import *
f,h0=int(sys.argv[1]),int(sys.argv[2]); w=make('brest',f,15,h0,[('frigate','Sirene','bound for Brest')]); v,h=hull(w,'Sirene'); log=None
for k in range(42):
    w.run(300); v2=w.vessels.find('Sirene')
    log=list(h.log)
    if v2 is None: print('gone at',w.clock.tick); break
for e in log:
    if 'ground' in e.kind or e.kind in('lookout.land_ahead','captain.state','ship.anchored','ship.lost','reckoning.fix') or 'lost' in e.text.lower() or 'wreck' in e.text.lower() or e.severity.name=='URGENT': print(e.tick,e.kind,e.text[:190])
for e in w.log:
    if 'Sirene' in e.text or 'lost' in e.text: print('   ours:',e.tick,e.text[:200])
