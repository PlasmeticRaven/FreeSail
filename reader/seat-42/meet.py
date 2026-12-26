# ruff: noqa
"""Where the two lines meet: is any key of such a save without a ruling, and are two games that differ by that seat alone two files? python meet.py"""
import sys; sys.argv=[sys.argv[0],"claude","nobody"]
from seat import *
import seat as M, json
w,_s,_d=game("driver"); d=json.loads(json.dumps(w.save())); print("keys with no ruling:",set(d)-set(replay.SAVE_RULINGS),{k for a in d["agents"] for k in a}-set(replay.AGENT_RULINGS))
f=Path(tempfile.mkdtemp()); p=replay.own_save_path(w,f); replay.save_to_file(w,p); print("the same game again:",replay.own_save_path(w,f).name)
M.via="codex"; v,_s,_d=game("driver"); print("the other door, else alike:",replay.own_save_path(v,f).name)
g,_=opened(p,"checkpoint"); print("taken up by its checkpoint:",replay.own_save_path(g,f).name)
