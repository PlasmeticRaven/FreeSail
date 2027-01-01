"""V55: one minute's look at Lisbon or Gibraltar or Brest and back: the ships' wind over the day after, beside a world that did not look. From a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); exec(open(__file__.rsplit("/",1)[0]+"/eye.py").read().split("still=make()")[0])
for where in (None,"48 20 N 4 50 W","38 40 N 9 30 W","36 00 N 5 30 W"):
    w=make(); w.run(600)
    if where: w.look_at(where)
    w.run(60); w.look_at("49 42 N 5 12 W"); out=[]
    for h in (0,6,6,12): w.run(h*3600+60); a=air(w); out.append([f"{v[0]*57.3:.0f} {v[1]*1.944:.0f}kn" for v in a.values()]+[len([s for s in w.systems.systems if not s.gone])])
    print(where,"| a minute, 6 h, 12 h, a day after:",out,flush=True)
