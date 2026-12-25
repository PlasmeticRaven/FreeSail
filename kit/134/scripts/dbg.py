import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_captains as T
wind=float(sys.argv[1]); near=None if sys.argv[2]=="0" else float(sys.argv[2])
w,tr=T._weighed_from_carrick_road(near,wind)
rock=w.chart.find_feature("the Black Rock").position; mk=T.Position(50.1424,-5.0250)
print(wind,near,len(tr),w.clock.tick,'leg',w.captain.leg_i,'rock %.3f mark %.3f'%(min(T._nm(a,rock) for a in tr),min(T._nm(a,mk) for a in tr)),'aground',bool(w.ship.extra.get('aground')))
for e in w.log:
    if 'Shaped a course' in e.text or e.kind in('ship.aground','ship.under_way','helm.course_given'): print('  ',e.tick,e.kind,e.text[:170])
if len(sys.argv)>3:
    a,b=int(sys.argv[3]),int(sys.argv[4])
    for e in w.log:
        if a<=e.tick<=b and not e.kind.startswith(("lookout.glass","lookout.sight","sail.trim","evolution.wait")): print('  .',e.tick,e.kind,e.text[:190])
