from batch import *
w=one('brest',180,3); v,h=hull(w,'Sirene')
for e in h.log:
    if e.tick>3000 and e.kind in('captain.state','order.accepted','ship.anchored','sounding','ship.brought_up','lookout.closing','lookout.land_ahead','bearing.taken','reckoning.fix','order.rejected','captain.hauls_off','reckoning.tide','captain.plan'): print(e.tick,e.kind,str(e.actor)[:30],e.text[:150])
print(h.position, h.wd if hasattr(h,'wd') else '')
