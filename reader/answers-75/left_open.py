# ruff: noqa
"""A question open at one station and not answered; the same model says no at another; a new program at each."""
from again import *
s,w=start(); g=s.g; out(s.b); q=br(g,"officer"); KS.read_whole(q,q.serve("state",{})); n=no(br(g,"watcher")); print("  open at the officer's:",q.phase,"| no at the watcher's:",n,"| new programs:",met(g))
print("  and the open one answered yes:",yes(q),{k:h.agent.released for k,h in w.agents.items()})
s,w=start(); g=s.g; c=br(g,"captain"); KS.read_whole(c,c.serve("state",{})); out(s.b); out(c); print("  two left in one second, no at one:",no(br(g,"officer")),met(g))
