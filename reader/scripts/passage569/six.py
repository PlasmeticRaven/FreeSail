import sys; A=sys.argv[:]; sys.argv=['x','0','1','none']
exec(open(__import__('os').path.dirname(A[0])+'/med.py').read())
J=[('messina',45,13),('messina',90,13),('messina',315,13),('brest',225,3),('brest',225,15),('st-malo',315,5),('messina',45,13,'det'),]
det=len(A)>3
for j in (J[:6])[int(A[1])::int(A[2])]:
    w=one(*j[:3])
    if det:
        v,h=hull(w,'Sirene')
        for e in h.log:
            if e.kind in('captain.state','order.accepted','sounding','lookout.land_ahead','reckoning.fix','ship.anchored','order.rejected','reckoning.tide','captain.plan','pilot.aboard') or 'ground' in e.kind: print('  ',e.tick,e.kind,str(e.actor)[:26],e.text[:230])
