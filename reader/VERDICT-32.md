# What a man says ashore (be27d4c4), read inside 6e2282ca

Read on `claude/ships-scratch-boat-right-man`, Python 3.11. The four files of be27d4c4 are the same in both. Compared with be27d4c4's parent.

**PASS by 6e2282ca. No must, no should.**

## What was asked

- **The court is heard from the quay: yes** (tried). With a court sitting at Falmouth, the accused's words are the log's `court.said`, "before the court at Falmouth" (`tests/test_court.py`, which fails on the parent and passes here). With no court he is told so: "No court martial sits; there is no court to speak to."
- **A word to one who stands with him is heard: yes** (tried), on the quay and in the boat: `tell` and `ask`, by name, surname and station. A man in another boat, or ashore at another port, is still refused.
- **Is anything let through that 343 rightly refused? No** (tried). From the quay and the boat: weigh, set the royals, call all hands, send the boat, a standing order, you have the deck, you may work the ship, and `tell the master to weigh` with the master aboard are all refused; the ship lies at anchor an hour after. 1,264 lines said with each of the people beside him in turn, two names in one line among them: 34 heard, each by the man beside him; none by a man aboard.
- **With a model at the officer's station, standing beside him:** the leave is heard and written, and the officer's own `weigh` from the quay is refused by place. Once aboard the officer may weigh, as on the parent without any word: the officer's own right, and no order across the water.
- **`take command of`** has its own words again.
- **The quick test fails by a plant: yes.** Five plants, all caught: the court off the list; `take command of` off the list; an order of hers put on a list of his; the man beside him wherever he is; a man aboard counted as beside.

## For later, one line

- A visitor ashore is not heard by the visited ship's captain standing beside: `say to Captain Pope: good day` is "too far off for anybody aboard the Lynx to hear you". The same on the parent.

## What ran

`tests/test_visitor_ashore.py`, `tests/test_court.py` and truth 7-364: 58 passed. On the parent `tests/test_court.py`: 1 failed, 7 passed.

## Not checked

The rest of 6e2282ca; the court beyond its being heard; the merge base's own words to a visitor; the whole test run. No consent file is touched by be27d4c4.

## The probe (the men beside him, each in turn)

```python
import os,sys; sys.path.insert(0,os.environ["TREE"]); import json
from tests.test_visitor_ashore import *
from tests.test_visitor_ashore import _run_until
from freesail.agents.agent import captain as cap_st
def quay(where="shore",beside=("Mr Pearce",),model=None):
    w,lynx=at_falmouth(); me=w.people.captain; h=None
    if model=="officer": h=Harness(w,officer_station(SamplingPolicy.in_lockstep(600,"urgent"),world=w),Fake([Reply()],loop=True),save=lambda *a:None); h.start(); w.run(2)
    typed(w,"go ashore"); _run_until(w,lambda: me.where==where and M.out_of_hearing(w.ship) is not None,3.0)
    for n in beside: p=w.people.find(n); p.aboard,p.where,p.port=False,me.where,getattr(me,"port",None)
    return w,lynx,me,h
def st(w): s=w.ship; return dict(anch=getattr(w.dealings,"anchored",None),deck=[(k,v.agent.has_deck,sorted(map(str,v.agent.allowances or {})),str(v.agent.grants)[:60],v.agent.general) for k,v in w.agents.items()],own=sum(1 for e in w.log if e.kind=="order.accepted"),stand=[r.text for r in w.standing.book.rules])
def show(w,l): n=len(w.log.all()); e=typed(w,l); print("  ",l[:75],"->",e.kind,"|",e.text[:190]); return e
import itertools
w,lynx,me,h=quay("shore",())
P=[p for p in w.people.people if p is not me]; print("people",[(p.name,p.role) for p in P])
WHO=[p.name for p in P]+["the "+p.role for p in P]+[p.name.split()[-1] for p in P]+["the officer","the officer of the watch","the second officer","the third officer","the master","the lookout","the watcher","the mate","the carpenter","the surgeon"]
ST=getattr(w,"stations",None); bad=0; ok=0; n=0; miss=[]
for b in P:
    keep=(b.aboard,b.where,b.port); b.aboard,b.where,b.port=False,"shore",me.port
    others=[q for q in P if q is not b]
    lines=[f"tell {x} to weigh" for x in WHO]+[f"tell {b.name} and {q.name} to weigh" for q in others[:4]]+[f"tell {q.name} and {b.name} to weigh" for q in others[:4]]+[f"say to {q.name}: {b.name} is here" for q in others[:4]]+[f"tell {q.name}, {b.name}: weigh" for q in others[:3]]+[f"tell {q.role} {b.name} to weigh" for q in others[:3]]+[f"tell {b.name}'s mate to weigh",f"tell the man with {b.name} to weigh",f"ask {others[0].name} if {b.name} is there"]
    for l in lines:
        n+=1; k=len(w.log.all()); e=w.submit(l)
        if e.kind in("agent.told","agent.asked"):
            s=str((e.data or {}).get("station")); hold=w.stations.holder(s) if s else None
            if hold is not b: bad+=1; print("HEARD ABOARD",b.name,"|",l,"->",e.text[:120],"| station",s,"held by",hold and hold.name,hold and hold.aboard)
            else: ok+=1
        elif l.startswith((f"tell {b.name} to",)) : miss.append((b.name,b.role,e.text[-150:]))
    b.aboard,b.where,b.port=keep
print("lines",n,"heard by the man beside",ok,"by one aboard",bad); [print("  the man beside not heard:",m) for m in miss]
```
