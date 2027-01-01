# ruff: noqa
"""By the desk, as a session of the harbour's comes back in the game opened again: what its brief says, and what it may do. And models that left. python desk.py (cwd a tree)"""
from held import *
from test_mcp_server import Game
def reopen(w,road="the checkpoint"):
    world=K._opened(K._closed(w),road); g=Game(w.tmp,world); v=object.__new__(K.Watch); v.tmp,v.g=w.tmp,g; return v,world
def W(): return K.Watch(Path(tempfile.mkdtemp()))
def rel(b): return [l.strip()[:330] for l in b.splitlines() if re.search(r"have the deck, since|has the deck|general authority to work|may now|by the captain's word|captain has told|told you|tack ship|the game was closed|again what",l) and not re.search(r"^The officer of the watch, with the deck, may|You are the officer of the watch, in",l)][:14]
print("#### seated, the same words"); w=W(); 
for o in ("tell the officer: do not tack ship on any account","you may not tack ship","you may not work the ship","I have the deck"): e=w.g.world.submit(o); print("  ",o,"->",e.text[:170],"| holds",w.held())
print("#### opened again, seated by the desk"); w=W(); v,world=reopen(w); world.submit("tell the officer: do not tack ship on any account"); _l,b,brief=v.session(); print("  holds",v.held()); print(*["   B: "+x for x in rel(brief)],sep="\n")
r=b.serve("readings",{}); print("   readings:",[l.strip()[:260] for l in r.splitlines() if "officer_of_the_watch" in l or "by the captain" in l][:4]); world.run(60); print("   orders tack ->",b.serve("submit_order",{"text":"tack ship"})[:260].replace("\n"," "))
print("#### the model left: in the game, and then closed and opened")
for how,a in (("opt_out",{"reason":"Enough."}),("opt_out",{"reason":"Enough.","final":True}),("stand_down",{"note":"Going."})):
    w=W(); w.b.serve(how,a); rels=w.h.agent.released; 
    try: K.replay.save_to_file(w.g.world,w.tmp/"closed.json"); world=K._opened(w.tmp/"closed.json","the checkpoint")
    except Exception as e: print(repr(e)); continue
    w.desk.harbour_mcp_stops(w.launch,closing=True); w.b.close(); w.desk.close_harbour_mcp(w.launch); print("  ",how,a,"released",rels,"held over",w.h.agent.held_over,"let_go",repr(w.h.agent.let_go)); g=Game(w.tmp,world); v=object.__new__(K.Watch); v.tmp,v.g=w.tmp,g
    try: _l,b,brief=v.session(); print("      comes again:",brief[:160].replace("\n"," "),"| holds",v.held() if not v.h.agent.released else "not seated")
    except Exception as e: print("      refused:",str(getattr(e,"words",e))[:200])
print("#### closed at the watch, opened; the same model leaves from ANOTHER station; then comes to the watch")
for final in (False,True):
    w=W(); v,world=reopen(w); c=K.GameClient("http://localhost:8000","watcher",http=v.g.http); b=K.M.Bridge(c,K.MODEL,wait=0.0,tell_owner=lambda t:None); K.read_whole(b,b.serve("state",{})); b.serve("opt_out",{"reason":"Not now.","final":final}); print("   final",final,"watcher released",world.agents["watcher"].agent.released)
    try: _l,b,brief=v.session(); print("      comes again:",brief[:230].replace("\n"," "),"| holds",v.held() if not v.h.agent.released else "not seated")
    except Exception as e: print("      refused:",str(getattr(e,"words",e))[:200])
print("#### closed twice, nobody seated between"); w=W(); v,world=reopen(w); K.replay.save_to_file(world,w.tmp/"c2.json"); world=K._opened(w.tmp/"c2.json","the checkpoint"); h=K._again(world); print("   holds",w.held(h))
