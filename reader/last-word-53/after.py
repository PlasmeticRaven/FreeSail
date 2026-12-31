# ruff: noqa
"""The clock held and the game saved; the officer then does one thing; the player ends the game, or begins another: is he asked first, and is what was done in any save? python after.py end|another <act>... (cwd a tree)"""
import sys; A=sys.argv[1:]; sys.argv=sys.argv[:1]
from harbour import *
from freesail.ui import server as SV
if hasattr(SV,"LAST_WORDS_WAIT_S"): SV.LAST_WORDS_WAIT_S=1.0
T="Zanzibar is what I would say of her"
def sv(b,n,**a): return b.serve(n,a)
def SB(b): return sv(b,"stand_by",until="eight bells")
ACT={"stands by again":lambda p,c,b:SB(b),
 "says a word, stands by":lambda p,c,b:(sv(b,"say",text=T),SB(b)),
 "a journal note alone":lambda p,c,b:sv(b,"journal",note=T),
 "says a word and is left with the floor":lambda p,c,b:sv(b,"say",text=T),
 "reads the state":lambda p,c,b:sv(b,"state"),
 "an order":lambda p,c,b:(sv(b,"submit_order",text="set the jib"),SB(b)),
 "a refused order":lambda p,c,b:(sv(b,"submit_order",text="heave to"),SB(b)),
 "asks the captain":lambda p,c,b:(sv(b,"submit_order",text="ask the captain whether "+T),SB(b)),
 "a standing order":lambda p,c,b:(sv(b,"submit_order",text='standing order "zz": every hour then heave the lead'),SB(b)),
 "goes below":lambda p,c,b:(sv(b,"submit_order",text="go below"),SB(b)),
 "hands the deck over":lambda p,c,b:(sv(b,"hand_over",note=T),SB(b)),
 "a handover note":lambda p,c,b:(sv(b,"handover_note",note=T),SB(b)),
 "is paused":lambda p,c,b:p.driver.world.agents["officer of the watch"].pause("the owner is asked"),
 "says a word, his program closes":lambda p,c,b:(sv(b,"say",text=T),SB(b),b.close()),
 "the owner tells him":lambda p,c,b:c.post("/api/order",json={"text":"tell the officer: "+T}),
}
PAUSED={"paused before the save, writes a note":lambda p,c,b:sv(b,"journal",note=T),"paused before the save, the owner resumes him":lambda p,c,b:c.post("/api/order",json={"text":"resume the officer of the watch"})}
def one(road,name):
    p,c=setup(); b=sit(c,wait=0.0); c.post("/api/order",json={"text":"you have the deck"}); SB(b); p.driver.tick(60); sv(b,"state"); SB(b)
    if name in PAUSED: p.driver.world.agents["officer of the watch"].pause("the owner is asked")
    p.driver.save("mine"); w=p.driver.world; n=len(w.log); (ACT|PAUSED)[name](p,c,b); kinds=[e.kind for e in list(w.log)[n:]]
    r=c.post("/api/harbour/end",json={}) if road=="end" else c.post("/api/harbour/start",json={"scenario":"data/scenarios/encounter.yaml"})
    kept=[f.name for f in (p.tmp/"saves").glob("*.json") if T in f.read_text()]; j=T in " ".join(e.text for e in w.agents["officer of the watch"].journal.entries)
    print(f"{road:8}{name:44}{'ASKED FIRST' if r.status_code==409 else 'goes, unasked' if r.status_code==200 else r.status_code} | lines {kinds} | in his journal {j} | in a save {kept or 'NONE'}",flush=True)
for n in A[1:] or [*ACT,*PAUSED]:
    try: one(A[0],n)
    except Exception as e: print(A[0],n,"RAISES",repr(e)[:200])
