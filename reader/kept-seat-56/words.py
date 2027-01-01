# ruff: noqa
"""The captain's words, first to the officer seated (then closed, opened, seated again), then to the empty station (closed, opened, the words, seated again): what the officer may do at the end, by the same function his orders are judged by, and what his brief says. python words.py (cwd a tree)"""
import sys,tempfile,re
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K
from test_mcp_server import Game
from freesail.world import reports
def reopen(w,road="the checkpoint"):
    world=K._opened(K._closed(w),road); g=Game(w.tmp,world); v=object.__new__(K.Watch); v.tmp,v.g=w.tmp,g; return v,world
def may(world):
    a=world.agents[K.OFFICER].agent; return a.has_deck,a.general,[x.text for x in reports.leaves_of(world.ship,a)],[g.said() for g in a.grants]
SC=[["tell the officer: shorten sail"],["tell the officer: shorten sail","tell the officer: belay that"],["tell the officer: belay that"],["you may not tack ship","tell the officer: tack ship when you see fit"],["you may not tack ship","you may tack ship"],["I have the deck","you have the deck"],["you may not work the ship","you may work the ship"],["tell the officer: do not tack ship on any account","tell the officer: you may tack ship"],["I have the deck","I have the deck"]]
if __name__=="__main__":
    for words in SC:
        print("==",words)
        for who in ("seated","empty"):
            w=K.Watch(Path(tempfile.mkdtemp()))
            if who=="seated":
                for o in words: e=w.g.world.submit(o); print("   seated |",o,"->",e.text[-190:])
            v,world=reopen(w)
            if who=="empty":
                for o in words: e=world.submit(o); print("   empty  |",o,"->",e.text[-190:])
            _l,b,brief=v.session(); world.run(60)
            print("  ",who.ljust(6),"AT THE END:",may(world)); print("       line:",[e.text for e in world.log if "takes the station again" in e.text][-1][-170:])
            allows=re.findall(r"[^.\n]*allow(?:s|ed) by name[^.\n]*",brief)[:3]; told=re.findall(r"[^\n]*captain's word, kept[^\n]*",brief)[:4]
            print("       brief:",[x.strip()[:200] for x in allows+told])
