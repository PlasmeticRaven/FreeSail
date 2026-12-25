"""A ship slept and woken: her account's error on waking, and a minute after, by whether a second was pegged on her board
when she slept; now and with bring_up. cwd = tree. hole.py [fix]"""
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"/scratch")
from tests.test_crews import hove_to_world, nm_between, put
from freesail.world import crews as K
if len(sys.argv)>1: import acctfix2; acctfix2.install()
for empty in (False,True):
    w=hove_to_world(); b=put(w,"merchant brig","britain","49 33 N 5 30 W","bound for Falmouth","bound for Falmouth")
    w.run(61); h=b.crew; e=[round(nm_between(h.navigation.account_now(),h.position),2)]; w.run(1800)
    for k in range(2):
        if empty: h.navigation.bring_up()
        K.demote(w,b); w.vessels.crewed_ids=tuple(i for i in w.vessels.crewed_ids if i!=b.id) if False else w.vessels.crewed_ids
        t0=w.clock.tick
        for _ in range(120):   # two hours asleep: the clock and her far body alone
            w.clock.tick+=60; b.brain.tick(); b.tick(w,60.0)
        n=h.navigation._n; K.promote(w,b); a=round(nm_between(h.navigation.account_now(),h.position),2)
        for _ in range(60): w.tick() if hasattr(w,"tick") else w.run(1)
        e.append((f"pegged {n}",a,round(nm_between(h.navigation.account_now(),h.position),2))); w.run(600)
    print("board empty at her sleep" if empty else "board in hand at her sleep",e,flush=True)
