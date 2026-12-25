import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_captains as T
C=T.C; Position=T.Position
from freesail.world.geo import bearing_and_distance as bd
def go(near,mark,at=(50.1249,-5.035),n=170):
    w=T.world_at(*at,ship_heading_deg=10.0)
    port=T._marked(w,near) if mark else w.dealings.ports["falmouth"]
    w.submit("set plain sail")
    w.dealings._tick_pilot = lambda *a, **k: None
    w.captain.set_intent("run home to Falmouth"); w.run(301)
    pl=C.Planner(w)
    w.captain.legs=[*pl._port_track(port,"from_sea")[-1:],*pl._port_track(port,"in")]; w.captain.leg_i=1
    w.captain._reload_leg_book(); w.captain._shape_leg()
    tr=[]
    for _ in range(n):
        w.run(10); tr.append((w.clock.tick,w.position.lat_deg,w.position.lon_deg))
        if w.at_anchor: break
    rock=w.chart.find_feature("the Black Rock").position; mk=Position(50.1424,-5.0250)
    print(near,mark,at,'rock %.3f mark %.3f anchor %s %s'%(min(T._nm(Position(*a[1:]),rock) for a in tr),min(T._nm(Position(*a[1:]),mk) for a in tr),w.at_anchor,w.captain.state))
    for e in w.log:
        if 'Shaped a course for' in e.text or 'ground' in e.kind:
            q=[a for a in tr if a[0]>=e.tick][:1]
            print('  ',e.tick,e.text[:150], '%.3f'%T._nm(Position(*q[0][1:]),mk) if q else '')
at=tuple(float(x) for x in sys.argv[1:3]) if len(sys.argv)>2 else (50.1249,-5.035)
for near,mark in ((None,False),(None,True),(0.2,True)): go(near,mark,at)
