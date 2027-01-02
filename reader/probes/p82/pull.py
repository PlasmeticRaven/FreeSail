"""V82: our boat by night and the consort's lantern: `pull for` her beyond a mile, by her name, by the light, and begun within a mile and gone on with; how the boat closes her. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p82/consort.py").read().split('if __name__')[0])
from freesail.world.geo import bearing_and_distance as bd
for nm in (0.9,1.1,1.3,2.0):
    w,v,at=world(nm,boat=True)
    for o in ("pull for the Active","pull for the light","pull for the brig-sloop","what is in sight"):
        e=w.submit(o); print(nm,w.daylight,o,'|','REFUSED' if e.kind=='order.rejected' else 'DONE',e.text.split('): ',1)[-1][:150],flush=True)
        if o.startswith('pull') and e.kind!='order.rejected':
            d0=bd(w.position,v.position)[1]; w.run(600); print('    closed by',round(d0-bd(w.position,v.position)[1]),'m in ten minutes, of',round(d0),'|',[x.text[:90] for x in list(w.log)[-4:]])
            break
w,v,at=world(0.9,boat=True); print('begun at 0.9:',w.submit("pull for the Active").text[:80])
for d in (1.1,1.4): v.position=destination(w.position,200.0,d*1852); v.crew and setattr(v.crew,'_position',v.position); w.run(120)
print('   then, a light at 1.4:',[x.text[:120] for x in list(w.log)[-4:]])
