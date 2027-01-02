import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
w,v=scene(); K=lambda: (w.clock.tick,sail_keys.key_of(w,v.id),w.lookout.shut_in(v.id) if hasattr(w.lookout,'shut_in') else None,w.lookout.__dict__.get('_sail_lost'),w.lookout.__dict__.get('_sail_raised'))
for at,n in ((None,2),((49.97,-5.17),5),((49.95,-5.22),3)):
    for _ in range(n): hold(w,v,at,1); print(at,*K())
