"""A signal made to a consort by night at each distance, lanterns lit and dark, clear and rain. night.py K [signal]"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); sig=sys.argv[2] if len(sys.argv)>2 else 'to heave to'; start=sys.argv[3] if len(sys.argv)>3 else '1805-06-12T23:00'
print('signal:',sig,start); print('miles ours hers weather | she reads | she answers | we are told | she does | our distance after')
for rain in ((False,True) if start.endswith('23:00') else (False,)):
  for mi in (0.8,1,2,2.9,3.1,4):
    for ours,hers in ((False,False),(True,False),(False,True),(True,True)):
        w=world([consort(mi,hers,far='far' in sys.argv)],rain=rain,start=start); v=w.vessels.find('Medusa')
        if ours: w.submit('hoist the stern lantern')
        w.run(180); t=w.clock.tick; d=nm(w,v); w.submit('make the signal '+sig); w.run(900)
        h=crewlog(v); R=[x for x in lines(h,t) if x[1] in('signal.read',)]; A=[x for x in lines(h,t) if x[1]=='signal.made']; O=[x for x in lines(w.log,t) if x[1] in ('signal.answered','signal.seen','signal.read')]
        D=[x.text[:90] for x in h if x.tick>t and (x.kind.startswith(('captain.','order.','ship.')) or 'ove to' in x.text or 'acked' in x.text) and 'hoist' not in x.text and 'standing' not in x.text][:3]; D2=[(x.tick-t,x.text[:70]) for x in h if x.tick>t and ('eave to' in x.text or 'eaving to' in x.text or 'ove to' in x.text or 'acked' in x.text or 'eef' in x.text or 'bout' in x.text)][:3]
        print(f"{d:.2f} {'lit' if ours else 'dark'} {'lit' if hers else 'dark'} {'rain' if rain else 'clear'} {'crewed' if v.crew is not None and v.crew.shape=='full' else 'far'} | {R[0][0]-t if R else 'no'} | {(A[0][0]-t, A[0][2][:60]) if A else 'no'} | {[(x[0]-t,x[2]) for x in O]} | {D2} {v.speed_kn:.1f} kn | {nm(w,v):.2f}",flush=True)
