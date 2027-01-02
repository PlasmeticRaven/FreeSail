"""V82: the consort's lantern by night from two cables to two miles, in clear and in thick weather: what the lookout has, and the hail, the boat sent and the boat's own pull. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p82/consort.py").read().split('if __name__')[0])
def go(nm,sky,o,boat=False):
    w,v,at=world(nm,boat=boat)
    if sky: w.game_scenario.sky=dict(sky); at(); w.run(61); at(); w.run(61); at()
    look=(w.own.lookout if boat and hasattr(w.own,"lookout") else w.lookout); s=[x.seen_as for x in look.sightings if x.feature.modern==v.id]
    e=w.submit(o); return s,w.daylight,('REFUSED ' if e.kind=='order.rejected' else 'DONE ')+e.text.split('): ',1)[-1][:120]
for sky in (None,{"weather":"rain","visibility":"a mile"},{"weather":"rain","visibility":"half a mile"},{"weather":"fog","visibility":"a cable"},{"weather":"overcast","visibility":"the horizon"}):
    print("=====",sky or "fine, clear")
    for nm in (0.1,0.2,0.35,0.5,0.7,0.9,1.0,1.2):
        try: a=go(nm,sky,"hail the Active"); b=go(nm,sky,"send the boat to the Active with the boatswain"); print(nm,a[0],a[1],'|',a[2],'|',b[2],flush=True)
        except Exception as e: print(nm,type(e).__name__,str(e)[:150])
print("===== from the boat")
for nm in (0.3,0.9,1.3,2.0):
    for o in ("pull for the Active","hail the Active"):
        try: a=go(nm,None,o,True); print(nm,o,a,flush=True)
        except Exception as e: print(nm,o,type(e).__name__,str(e)[:200])
