# ruff: noqa
"""The game ended with him at his station with the deck; opened from that save, gone on with, by another program or by the same chat; he stands down at the end of his watch; the save of the first ending opened again in the same program."""
from relief import *
import shutil
for who in ("another program","the same chat"):
    t,s,w=seated(); first=end(s,t); f=t/"saves"/"first-ending.json"; shutil.copy(first,f); v=start(s,f)
    if who=="the same chat":
        b=s.b
        for _ in range(4):
            KS.read_whole(b,b.serve("stand_by",{"until":"eight bells"}))
            if not v.agents[OFF].agent.released: break
    else: b=sit(s.g)
    print("==",who,"| gone on with:",b.phase,st(v)); s.g.driver.tick(60); leave(b,v.agents[OFF],"stand_down"); print("    he stood down:",st(v)["released"]); s.g.driver.tick(30); ask(s,f,"the first ending's save")
