from lib import *
for a,b,h,k,f in [tuple(float(x) if i not in(2,) else int(x) for i,x in enumerate(l.split())) for l in open(os.environ['S']+'/of/pw.txt')]:
    w=mk('cutter',(a,b),h,k,f); w.run(5); g=w.ground; L=w.ship.hull.spec.length_waterline_m; print('##',a,b,'length',round(L,1),'tide',round(w.tide_height_m,2),'aground',g.aground,g.grounded.where if g.grounded else None,'rock',g.grounded.rock,'under keel (least)',g._by_the_chart(w.position),'grip',g.grip_kn(w.chart.aground(w.position,w.ship.heading,L,w.ship.hull.spec.draught_m,0.0,tide_m=w.tide_height_m)))
    for brg in range(0,360,45):
        r=math.radians(brg); print('   ',brg,[round(x,1) if (x:=g._by_the_chart(w.position.advanced(d*math.sin(r),d*math.cos(r)))) is not None else None for d in (0,2,5,10,15,20,30,50,100)], g.water_to(r))
    e=w.submit('tow her with the boat'); print(e.text[-160:]); print([x.text for x in w.log if x.kind=='ship.aground'])
