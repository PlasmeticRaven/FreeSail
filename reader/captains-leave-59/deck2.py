# ruff: noqa
from deck import *
def p1():
    "paused by the owner"
    w,h=T._seated(); print("   ",h.pause("the owner","the owner") if h.pause.__code__.co_argcount>2 else h.pause("the owner")); sub(w,"go below"); print("    state",h.agent.state,"deck",h.agent.deck); h.resume(); print("    resumed: deck",h.agent.deck); who(w)
def p2():
    "the captain turns in from the deck when he is tired"
    w,h=T._seated(); c=w.people.captain
    for k in range(30):
        w.run(1800); e=w.submit("turn in")
        if e.kind!="order.rejected": break
    print("   after",(k+1)/2,"h:",e.text[:220]); print("    where",c.where,"asleep",c.needs.asleep,"| officer's deck",h.agent.deck,"|",[x.text[:150] for x in w.log if "deck is" in x.text or "deck," in x.text][-2:]); who(w)
def p3():
    "the older save of the sick berth, by the checkpoint: the captain comes back to his command"
    import json; from freesail.core import replay; from freesail.api.session import ship_factory
    w,r=replay.load_report(Path(sys.argv[1])/"0.json",ship_factory); w.run(60)
    for o in ("set the royals","come on deck","I have the deck"): sub(w,o)
    w.run(60); print("   ",[x.text[:120] for x in w.log if x.kind.startswith("ship.command")]); from freesail.agents import tools; print("    officer may send for Mr Harvey:",not tools.judge(w,OFFICER,"send for Mr Harvey")[1])
if __name__=="__main__":
    print("-----"); s(p2); s(p3)
