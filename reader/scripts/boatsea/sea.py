from lib import *
for pairs in ([(0,12),(30,20),(60,30),(120,40),(240,50)],):
    w,h=make(pairs); print([(b.name,b.length_ft,bool(getattr(b,'file',None))) for b in w.ship.spec.boats]); print(h and [(b.name,b.length_ft) for b in h.ship.spec.boats]); last=None
    for k in range(600):
        w.run(60); s=sea(w)
        if s!=last: print(k,'min',s,'wind',round(units.ms_to_kn(w.wind.speed) if hasattr(units,'ms_to_kn') else 0)); last=s
