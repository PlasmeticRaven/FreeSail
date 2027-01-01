# ruff: noqa
"""`may_give` beside what the officer's own tool does with the same order: every order of the vocabulary that a report can name, by the officer's state; each tried in a child of its own."""
import sys,os,json,re
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R)]
from tests.test_captains_leave_153 import _seated,HIS,OFFICER,tools
from freesail.orders import grammar
from freesail.orders.vocabulary import load_vocabulary
from freesail.world import leave
V=load_vocabulary(); SUF=["","the royals","the main topsail","the main royal yard","north","the spare anchor","the longboat","ten fathoms","the lizard","the foremast","the officer of the watch","twenty tons of water"]
STATES={"nothing":(),"the deck":("you have the deck",),"the deck and general":("you have the deck","you may work the ship"),"general, no deck":("you have the deck","you may work the ship","I have the deck"),"a leave by name":("you may tack ship",),"deck, captain below":("you have the deck","go below"),"deck and general, captain below":("you have the deck","you may work the ship","go below")}
REF=re.compile(r"may not |has not the deck|without the captain|no authority|may be allowed by name")
def child(f):
    r,w=os.pipe(); p=os.fork()
    if p==0:
        try: o=f()
        except BaseException as e: o="RAISED "+repr(e)[:200]
        os.write(w,json.dumps(o).encode()[:60000]); os._exit(0)
    os.close(w); d=b""
    while (c:=os.read(r,65536)): d+=c
    os.close(r); os.waitpid(p,0); return json.loads(d)
for st,lines in STATES.items():
    w,h=_seated(*lines); seen={}; odd=[]
    for verb in V.verbs:
        for s in SUF:
            t=f"{verb} {s}".strip()
            try: grammar.parse(w.ship,t,V)
            except Exception: continue
            o=leave.named_in(w.ship,V,f"I am about to {t}, sir")
            if o: seen.setdefault(o,t)
            break
    agree=[0,0]
    for o in seen:
        may=tools.may_give(w,OFFICER,o); got=str(child(lambda: tools.call(w,OFFICER,"submit_order",{"text":o}))); refused=bool(REF.search(got))
        def says():
            w.submit(f"say to the captain I am about to {seen[o]}, sir",actor=HIS); return w.submit("tell the officer Very well").text
        told="No leave is given" in str(child(says))
        if may==refused or told==may: odd.append((o,"may" if may else "may not","refused" if refused else "carried","told no leave" if told else "silent",got[:150]))
        else: agree[may]+=1
    print(f"== {st}: orders {len(seen)}; agree: may {agree[1]}, may not {agree[0]}; odd {len(odd)}",flush=True)
    for x in odd: print("   ",x,flush=True)
