"""V82: the hail as ruled: a stranger and a consort in a fog, silent and heard, and behind a name learnt or not; who is answered. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p82/consort.py").read().split('if __name__')[0])
import freesail.world.ships as SH
real=SH._sound_of; SH._sound_of=lambda v,nm: "" if getattr(v,"name","")=="Racoon" else real(v,nm)
FOG={"weather":"fog","visibility":"a cable"}
def scene(ours,learnt,signals,nm,mine=False):
    w=world_at(49.5,-5.5,climatology=True,sky={"weather":"fine","visibility":"the horizon"},crewed={"cap":0}); w.submit("heave to")
    at=destination(w.position,200.0,(0.3 if learnt else 3.0)*1852)
    order(w,f'ship: a brig-sloop "Racoon" of Britain at {at.lat_deg:.5f} N {-at.lon_deg:.5f} W, cruising off the Lizard, intent: cruise off the Lizard within 5 miles')
    if ours: order(w,'ship "Racoon": under the orders of the ship')
    v=w.vessels.find("Racoon"); w.run(61)
    if learnt: w.submit("hail the brig-sloop"); w.run(61)
    w.game_scenario.sky=dict(FOG); S.vessel_locker(v).fog_signals=signals
    hush=lambda: None if signals else (setattr(S.vessel_locker(v),'fog_signals',False),S.vessel_locker(v).flying.clear())
    if mine: w.submit("keep the fog signals")
    v.position=destination(w.position,200.0,2*1852); w.run(61); w.run(61)
    if v.hailed: pass
    n=len(list(w.log))
    for _ in range(3): (v.position.__class__, setattr(v,'position',destination(w.position,200.0,nm*1852)), [ (hush(), w.run(1)) for _ in range(61)])
    v.position=destination(w.position,200.0,nm*1852)
    s=[x.seen_as for x in w.lookout.sightings if x.feature.modern==v.id]
    log=[(e.kind,e.text[:130]) for e in list(w.log)[n:] if 'hail' in e.kind or 'hail' in e.text.lower() or 'Racoon' in e.text]
    return s,log,[w.submit(o).text[:190] for o in ("hail the Racoon","hail the brig-sloop","hail her")]
for ours in (False,True):
  for learnt in (False,True):
    for sig in (False,):
      for nm in (0.3,):
        s,log,a=scene(ours,learnt,sig,nm); print("OURS" if ours else "stranger","name learnt" if learnt else "never learnt","her drum" if sig else "silent",nm,'sighted',s,'\n    log',log,*['\n    '+x for x in a],flush=True)
s,log,a=scene(False,False,False,0.3,True); print("OUR drum, she silent",s,log,a)
