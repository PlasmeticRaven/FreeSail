"""An old save opened here, and every boat that had no file taken: to her, away, back, hoisted in; and the tow. old_boats.py DIR"""
import os,sys,json,glob; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from freesail.core import replay; from freesail.api.session import ship_factory
from freesail.world.geo import bearing_and_distance as bd
D=sys.argv[1]; I=json.load(open(D+"/index.js"))
for n,x in I.items():
    if not n.endswith("-in") or (len(sys.argv)>2 and not any(a in n for a in sys.argv[2:])): continue
    for b in x["nofile"]+["TOW"]:
        w,r=replay.load_report(f"{D}/{n}.json",ship_factory); home=w.followed; T=[]
        def s(t): e=w.submit(t); T.append(("REFUSED " if e.kind=="order.rejected" else "")+e.text[:110]); return e
        if b=="TOW":
            s("furl all sail"); w.run(600); e=s("tow her with the boat to the NE"); p=w.position; v=[]
            for _ in range(4): w.run(600); q=w.position; v.append(round(bd(p,q)[1]/600*1.9438,2)); p=q
            s("the boat alongside"); w.run(300); print(f"  {n} TOW (wind 6 knots, bare poles), made good, knots: {v} | {T[1][:130]} | {w.submit('the boat').text}"); continue
        s("go to "+b); ok=w.followed!=home; s("give way"); s("pull for SE"); w.run(300); sp=getattr(getattr(w.ship,"state",None),"speed",None); sp=w.submit("the speed").text
        s("return to the ship"); w.run(900); s("come alongside"); w.run(400)
        print(f"  {n} {b}: taken {ok}; {sp[:60]}; home {w.followed==home}; boats: {w.submit('the boat').text}; {'; '.join(t for t in T if t.startswith('REFUSED'))[:300]}"); sys.stdout.flush()
