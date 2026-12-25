# ruff: noqa
"""A leave that stands, then held for the captain's word: the line he reads, and the officer's order given."""
from tests.test_knowledge import world_at, _officer_seated
from freesail.agents import tools
for first, then in (("you may tack ship","you may tack ship when I give the word"),("tell the officer to tack ship","tell the officer wait to tack ship till I come up")):
    w=world_at(); s=_officer_seated(w); w.submit(first); e=w.submit(then); print("CAPTAIN:",then,"\nLOG:",e.text)
    print("OFFICER 'tack ship':",str(tools.call(w,s.station.name,"submit_order",{"text":"tack ship"}))[:260])
