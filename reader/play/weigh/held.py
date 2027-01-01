"""Held at a short stay for the other tack (Ceuta, N; Spithead, N): what may be ordered from there, left there through the tide and a blow, and saved there by three roads. held.py make|play|open DIR"""
import sys,math,json,pathlib; A=sys.argv[:]; sys.argv=['x','frigate-36','9','12','ceuta','18']; exec(open(A[0].rsplit('/',1)[0]+'/sweep.py').read().split("pts='N")[0])
from freesail.core import replay; from freesail.api.session import ship_factory; O=pathlib.Path(A[2]); O.mkdir(exist_ok=True,parents=True)
R={p:region(p) for p in ('ceuta','portsmouth')}; SC={'ceuta':(0.0,'get under way on the starboard tack and steer NNE','larboard'),'portsmouth':(0.0,'get under way on the starboard tack and steer ESE','larboard')}
def held(port,knots_=None):
    w=begin(port,SC[port][0]); w.submit(SC[port][1]); 
    for k in range(3000):
        w.tick()
        if any(e.kind=='evolution.failed' and e.tick==w.clock.tick for e in w.log): return w
    print('never held'); return w
def st(w): a=next((x for x in w.ship.extra['ground_tackle'].anchors if x.scope_m),None) if 'ground_tackle' in w.ship.extra else None; return f"{w.clock.tick} rel {rel(w):.0f} way {w.ship.dyn.u/KN:.1f} aground {w.ground.aground} scope {getattr(a,'scope_m',0):.0f} held_for {getattr(a,'held_for',None)} at {w.ship_x:.0f},{w.ship_y:.0f}"
def news(w,t): return [(e.tick,e.kind,e.text[:230]) for e in w.log if e.tick>=t and e.kind.startswith(('evolution.f','anchor','ship.un','ship.ag','ship.an','ship.ab','order.rej'))][:7]
def go(w,os_,mins=25):
    t=w.clock.tick
    for o in os_:
        if isinstance(o,int): w.run(o); continue
        e=w.submit(o); e.kind=='order.rejected' and print('     REJECTED',o,e.text[:200])
    w.run(mins*60); print('    ',os_,'->',st(w)); [print('        ',x) for x in news(w,t)]
L=lambda w:[(e.tick,e.kind,e.text) for e in w.log]
if A[1]=='make':
    w=held('ceuta') ; replay.save_and_say(w,O/'held.json'); print('held',st(w)); 
    w=begin('ceuta',0.0); w.submit('heave short'); w.run(1500); print('short',st(w),news(w,0)); replay.save_and_say(w,O/'short.json'); w=begin('ceuta',0.0); w.submit(SC['ceuta'][1]); w.run(700); print('midway',st(w)); replay.save_and_say(w,O/'midway.json')
elif A[1]=='open':
    for n in ('held','short','midway'):
        for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
            try: w=replay.load_report(O/(n+'.json'),ship_factory)[0] if road=='checkpoint' else replay.replay(json.load(open(O/(n+'.json'))),ship_factory,road=road)
            except Exception as z: print(n,road,'REFUSED',type(z).__name__,str(z)[:200]); continue
            a=st(w); w.submit(SC['ceuta'][1]); w.run(2400); print(n,road,'at the save',a,'| ordered again, forty minutes on',st(w),hash(str(L(w)))%10**8,[x[2][:110] for x in news(w,0)][-3:],flush=True)
else:
    for p in SC:
        print('==',p); w0=held(p); print('   ',st(w0)); print('   ',[e.text for e in w0.log if e.kind=='evolution.failed']); c=lambda: replay.trial_copy(w0,raising=True); o,named=SC[p][1],f'get under way on the {SC[p][2]} tack'
        for os_ in ([named],[o],['get under way on the starboard tack'],['get under way'],[600,o],['veer to forty fathoms',600,o],['steer NNE',o],['weigh anchor'],['set the topsails'],['furl all sail',600,o],[named,o]): go(c(),os_)
        w=c(); go(w,[],360); w=c(); w.wind.direction_from and None; go(w,[],60)
