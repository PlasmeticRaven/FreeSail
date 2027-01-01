"""One departure by a person's order, her track from the cast. track.py PORT WIND TACK COURSE LIE_MIN"""
import sys; A=sys.argv[:]; sys.argv=['x','frigate-36','9','12',A[1],'18',A[5]]; exec(open(A[0].rsplit('/',1)[0]+'/sweep.py').read().split("pts='N")[0])
w=begin(A[1],float(A[2])); w.submit(f'get under way on the {A[3]} tack and steer {A[4]}'); aw=None; seen=len(w.log)
for k in range(3600):
    w.tick()
    for e in list(w.log)[seen:]:
        if e.kind.startswith(('evolution.step','ship.','ground')) and (aw or 'weigh' in e.text) and 'eeway' not in e.text: print(f'  {w.clock.tick-(aw or w.clock.tick)}s {e.text[:170]}')
        if 'is aweigh' in e.text: aw=w.clock.tick
    seen=len(w.log)
    if aw and (w.clock.tick-aw)%60==0: print(f'     {(w.clock.tick-aw)//60}: head {math.degrees(w.ship.dyn.heading)%360:.0f} {w.ship.dyn.u/KN:.1f} kn at {w.ship_x:.0f},{w.ship_y:.0f}')
    if w.ground.aground or (aw and w.clock.tick-aw>18*60): break
