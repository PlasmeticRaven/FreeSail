# ruff: noqa
"""An officer through the local runner's door (its client half, scripted) says a word after the save; the player ends the game. python local.py (cwd a tree)"""
from harbour import *
from freesail.agents.model import Reply, ToolCall
from freesail.ui import server as SV
if hasattr(SV,"LAST_WORDS_WAIT_S"): SV.LAST_WORDS_WAIT_S=1.0
T="Zanzibar is what I would say of her"; SB=Reply(calls=(ToolCall("stand_by",{"until":"eight bells"}),))
p,c=setup(); g=GameClient("http://localhost:8000","officer",http=c); g.station(W,"runner"); g.turns(); g.reply(SB); h=p.driver.world.agents["officer of the watch"]; p.driver.tick(60); print("standing by",h.agent.standing_by)
p.driver.save("mine"); n=len(p.driver.world.log); g.reply(Reply(text=T)); g.reply(SB); print("lines",[e.kind for e in list(p.driver.world.log)[n:]],"| in his journal",T in " ".join(e.text for e in h.journal.entries))
r=c.post("/api/harbour/end",json={}); print("end:",r.status_code,str(r.json().get("lines") or r.json())[:150],"| in a save",[f.name for f in (p.tmp/"saves").glob("*.json") if T in f.read_text()] or "NONE")
