# ruff: noqa
"""A station nobody holds in an older save: what is told of it, and what its next holder has."""
import sys
from freesail.core import replay
from freesail.agents import Fake, tools
from freesail.agents.seat import seat_player
from freesail.api.session import ship_factory
from officer_scenes import O, Mind
w,r=replay.load_report(sys.argv[1]+"/empty.json",ship_factory); a=w.agents[O].agent
print("load:",[x for x in r.words if "lapsed" in x],"| notices",a.notices); print("reading:",w.submit("the officer of the watch").text)
print("may:",tools.told_order(w,O,"set the royals")); w.agents[O].reseat(Fake([Mind()],loop=True),identity="x",door="runner")
print("next holder may:",tools.told_order(w,O,"set the royals"),a.leaves_said())
w,_=replay.load_report(sys.argv[1]+"/empty.json",ship_factory); s=seat_player(w,"officer")
print("a player after a model: ",w.submit("tell the officer to heave to").text,s.agent.leaves_said())
