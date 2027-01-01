"""One Falmouth departure by the rules captain, her log from the weighing, with her track. log.py WIND SEED HOUR"""
import sys; A=sys.argv[:]; sys.argv=['x','0']; src=open(A[0].rsplit('/',1)[0]+'/rules.py').read().split("for port,to in")[0]; exec(src)
w=game('falmouth','plymouth',float(A[1]),int(A[3]),seed=int(A[2])); n=0
def relw(): return (math.degrees(w.wind.direction_from-w.ship.dyn.heading)+180)%360-180
print('lies',round(relw())); n=0
for k in range(44*60):
    w.tick(); L=list(w.log); new=L[n:]; n=len(L)
    for e in new:
        if e.kind.startswith(('order','evolution','helm','ship.','captain','ground','lookout.land','pilot')) or 'aweigh' in e.text or 'yards' in e.text:
            if w.clock.tick>20*60 or 'weigh' in e.text: print(f'{w.clock.tick//60}:{w.clock.tick%60:02d}',e.kind,'|',e.text[:150])
    if w.clock.tick>22*60 and w.clock.tick%60==0: print(f'      {w.clock.tick//60}: head {math.degrees(w.ship.dyn.heading)%360:.0f}, wind {relw():.0f} off, {w.ship.dyn.u/KN:.1f} kn, at {w.ship_x:.0f},{w.ship_y:.0f}')
    if w.ground.aground: break
