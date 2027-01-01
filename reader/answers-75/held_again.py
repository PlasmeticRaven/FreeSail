# ruff: noqa
"""The officer's chat leaves; another chat of that model says yes and is seated AT THE SAME STATION; the first chat says `opt_out` again."""
from again import *
for drop in (False,True):
    s,w=start(); g=s.g; print(out(s.b)[:60]); b=br(g,"officer"); print(yes(b)); n=len(w.log); g.driver.tick(5) 
    if drop: print("the second stands down:",out(b,"stand_down")[:50])
    print("the first again:",out(s.b)); print("  log:",[e.text[:110] for e in list(w.log)[n:] if "left" in e.text]); print("  captain's door:",met(g,("captain",)),"| the officer's seat held",not w.agents[OFF].agent.released)
    print("  for good by the first:",out(s.b,"opt_out",reason="No.",final=True)[:110],met(g,("watcher",)))
