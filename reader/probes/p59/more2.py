"""V60: follow of a far ship, saved while she is followed and opened by both roads, in a player's game and an observed world; an observed world whose nearest ship goes. save|near from a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); WHAT=sys.argv[1]
exec(open(__file__.rsplit("/",1)[0]+"/follow.py").read().split("for how in")[0])
def sy(w): return [(s.kind,round(s.x_km,3),round(s.y_km,3),round(s.anomaly_hpa,4)) for s in w.systems.systems],tuple(round(x,3) for x in w.systems.centre_km)
def both(w,tag):
    d=T/tag; d.mkdir(); j=d/"j"; j.mkdir(); replay.save_to_file(w,d/"s.json"); shutil.copy(d/"s.json",j); L=log(w)
    opened=[(k,)+replay.load_report(f,ship_factory) for k,f in (("checkpoint",d/"s.json"),("journal",j/"s.json"))]
    def on(x):
        x.run(1800)  # still followed: let go after a checkpoint, an observed world stops, on the trunk too (chart.py)
        return sy(x),log(x),wind(x) if x.observed else (round(x.wind.direction_from*57.3),round(x.wind.speed*1.944))
    a=None; L0=sy(w); R=[(k,r.how,sy(x)==L0,log(x)==L,x) for k,x,r in opened]; a=on(w); print(tag,"played on",a[2],a[0][1],len(a[0][0]))
    for k,how,s1,l1,x in R: b=on(x); print("  ",k,how,"at the load: systems",s1,"log",l1,"| half an hour on: systems",b[0]==a[0],"log",b[1]==a[1],b[2],flush=True)
if WHAT=="save":
    w=make(); w.run(600); w.follow("Bb"); w.run(300); both(w,"observed")
else:
    w=make(); w.run(600); print("two ships",sy(w)[1],wind(w)); v=w.vessels.find("Aa"); v.done="gone"; w.run(60); print("the near one gone: the centre goes to the far one",sy(w)[1],len(sy(w)[0]),"systems"); w.run(3600); print("an hour on",sy(w)[1],len(sy(w)[0]),"systems")
