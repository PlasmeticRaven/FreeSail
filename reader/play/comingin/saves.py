"""Saves in the middle of a coming-in, opened by three roads and sailed on to the same end. saves.py DIR TICKS in PORT OTHER WIND HOUR KNOTS SHIP HOURS   (TICKS: comma list; c+N = N s after the first cry close ahead / the first standing off)"""
import sys,json,pathlib; A=sys.argv[:]; T=A[2].split(','); sys.argv=[A[0],A[1],*A[3:]]; src=open(A[0].rsplit('/',1)[0]+'/port.py').read(); exec(src.replace("__name__=='__main__'","False"))
from freesail.core import replay; from freesail.api.session import ship_factory
O=pathlib.Path(A[1]); O.mkdir(parents=True,exist_ok=True); w=game(); L=lambda w:[(e.tick,e.kind,e.text) for e in w.log]; saves=[]; first=None
end=int(float(hours)*3600); want=[t for t in T if not t.startswith('c')]; rel=[int(t[2:]) for t in T if t.startswith('c')]
def st(w): return (w.clock.tick,round(w.position.lat_deg,7),round(w.position.lon_deg,7),w.captain.state,w.captain.leg_i,'standing_off' in w.captain._business)
while w.clock.tick<end and not w.ground.aground:
    w.run(10)
    if first is None and ('standing_off' in w.captain._business or any(e.kind=='lookout.land_ahead' and 'lose ahead' in e.text for e in w.log)): first=w.clock.tick; print('first stood off or cried close at',st(w)); want+=[str(first+r) for r in rel]
    for t in list(want):
        if w.clock.tick>=int(t): want.remove(t); f=O/f'{port}-{t}.json'; replay.save_and_say(w,f); saves.append((f,st(w),len(L(w))))
E0=(st(w),'AGROUND' if w.ground.aground else 'anchored' if w.at_anchor else 'at sea'); print('played to',E0,w.log.digest()[:12])
for f,s,n in saves:
    for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: x=replay.load_report(f,ship_factory)[0] if road=='checkpoint' else replay.replay(json.load(open(f)),ship_factory,road=road)
        except Exception as z: print(f.name,road,'REFUSED',type(z).__name__,str(z)[:300],flush=True); continue
        a=st(x)==s; x.run(w.clock.tick-x.clock.tick); print(f.name,s,road,'same at the save',a,'| same end',st(x)==E0[0],'| same log',L(x)==L(w),flush=True)
