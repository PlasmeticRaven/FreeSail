# ruff: noqa
"""A leave that stands, then the same order held for the captain's word: what the officer may do."""
from tests.test_knowledge import world_at, _officer_seated
from freesail.agents import tools
for held in ("tack ship when I give the word","tack ship, but not till I come up","tack ship, but not till I say","wait till I come up, then tack ship","wait to tack ship till I come up","when I give the word, tack ship","when I say, tack ship"):
    row=[]
    for first in (None,"tell the officer to tack ship","you may tack ship"):
        for how in ("tell the officer ","you may "):
            w=world_at(); s=_officer_seated(w)
            if first: w.submit(first)
            t=w.submit(how+held)
            row.append(f"{(first or 'nothing')[:8]:>8}/{how[:4]}:{'MAY' if tools.told_order(w,s.station.name,'tack ship') else 'no'}")
    print(held,"|",*row); 
print(t.text)
