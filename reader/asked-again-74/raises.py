# ruff: noqa
"""The yes that cannot seat: the shortest ways to it."""
from again import *
def T(n,f):
    s,w=start()
    try: r=f(s,w)
    except Exception as e: r="RAISED "+type(e).__name__+" "+str(e)[-150:]
    print("  ",n,"->",r,flush=True)
def go(dt1,dt2,dt3,at2="captain",again="captain",hold=True):
    def f(s,w):
        g=s.g
        if hold:  # holds two stations, leaves each
            c=br(g,at2); KS.read_whole(c,c.serve("state",{})); out(s.b); g.driver.tick(dt2) if dt2 else None; out(c)
        else:
            out(s.b); g.driver.tick(dt1) if dt1 else None; c=br(g,at2); yes(c); g.driver.tick(dt2) if dt2 else None; out(c)
        g.driver.tick(dt3) if dt3 else None
        return yes(br(g,again))
    return f
for again in ("officer","captain","watcher"):
    T(f"holds two, leaves both in one second, yes at the {again}",go(0,0,0,again=again)); T(f"   the same, a minute between",go(0,60,60,again=again))
    T(f"leaves, yes at the captain's, leaves, in one second; yes at the {again}",go(0,0,0,again=again,hold=False)); T(f"   the same, a minute between each",go(60,60,60,again=again,hold=False))
