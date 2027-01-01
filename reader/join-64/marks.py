# ruff: noqa
"""The mark over generations of saves by mixed roads; two stations of one model in one ship."""
from after593 import *
print("== generations: opened by a road, run on, saved, opened by the next; then the old chat leaves")
for order in ((0,1,2),(1,2,0),(2,0,1),(1,1,1),(2,2,2)):
    t,s,w=seated(); p=t/"0.json"; replay.save_to_file(w,p); ok=[]
    for i,r in enumerate(order):
        v=openp(p,ROADS[r]); v.run(7); v.submit("sound the well"); p=t/f"{i+1}.json"; replay.save_to_file(v,p); ok.append(all(same(p,v)))
    g=Game(t); v=openp(p); g.driver.replace_world(v); s.b.game.http=g.http; leave(s.b,v.agents[OFF],"opt_out"); print("  ",order,"one log and one mark each time",ok,"| left:",st(v)["released"],"deck",st(v)["deck"])
print("== two stations of one model in one ship")
for who in ("officer","watcher"):
  for how in ("stand_down","opt_out","for good"):
    out=[]
    for live in (True,False):
        t,s,w=seated(); b2=bridge(s.g,"watcher"); KS.read_whole(b2,b2.serve("state",{})); b2.serve("stand_by",{"until":"eight bells"}); seals={k:h.door_seal for k,h in w.agents.items()}
        g,v=s.g,w
        if not live:
            p=t/"two.json"; replay.save_to_file(w,p); g=Game(t); v=openp(p); g.driver.replace_world(v); s.b.game.http=b2.game.http=g.http
        b,at=(s.b,OFF) if who=="officer" else (b2,"watcher"); n=len(v.log); leave(b,v.agents[at],how); q=t/"q.json"; replay.save_to_file(v,q)
        out.append((tuple((k,h.agent.released,h.agent.has_deck) for k,h in v.agents.items()),tuple(told(v,n)))); three=same(q,v)
        other=b2 if who=="officer" else s.b; y=KS.read_whole(other,other.serve("stand_by",{"until":"eight bells"})); out[-1]+=((other.phase,v.agents["watcher" if who=="officer" else OFF].agent.released),)
    print("  ",who,how,"| as in the living game:",out[0]==out[1],"| two marks",len(set(seals.values()))==2 and all(seals.values()),"| roads",three,"|",out[1][0],out[1][2])
    if out[0]!=out[1]: print("      living:",out[0],"\n      opened:",out[1])
