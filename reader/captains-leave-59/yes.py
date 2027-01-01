# ruff: noqa
"""By a seated officer: what he asks, the captain's plain yes, what stands after, what is said to each, and what the officer's next refusal says."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import tests.test_captains_leave_153 as T
from freesail.agents import tools
def play(ask,yes,order="tack ship",then=()):
    w,h=T._seated(); told0=len(h.agent.told or []); w.submit(ask,actor=T.HIS); e=w.submit(f"tell the officer {yes}")
    print(f"- {ask.split('captain ')[1]!r} / {yes!r} -> leaves {T._leaves(h)} | may {order}: {T._may(w,order)}")
    tail=e.text.split(':',1)[1].strip()
    if not T._leaves(h): print("     the captain's line:",tail[-170:]); print("     the officer's next refusal:",str(tools.judge(w,T.OFFICER,order)[1])[:330])
    for t in then: x=w.submit(t[1],actor=t[0]); print("    ",t,"->",x.kind,x.text[-150:],"| leaves",T._leaves(h))
    return w,h
if __name__=="__main__":
    print("## what is taken"); 
    for a in ("whether to tack ship","whether I should tack ship","I should like to tack ship","shall we tack ship?"): play("ask the captain "+a if a[0]!="I" else "say to the captain "+a,"Very well")
    print("## what is not")
    for a in ("should I tack ship?","can I tack ship?","will you let me tack ship?","do you wish me to tack ship?","I am for tacking ship, sir, if you please"): play("ask the captain "+a,"Yes")
    print("## the order asked for, and nothing beside it")
    play("ask the captain may I send for Mr Harvey's opinion?","Yes","send for Mr Harvey"); play("ask the captain may I fire?","Aye","fire a broadside"); play("ask the captain may I take in the royals? The wind is freshening and we must tack ship.","Aye"); play("say to the captain I should like to tack ship. She will miss stays, I fear.","Very well")
    print("## spent, and taken back")
    play("ask the captain may I set the royals?","Aye","set the royals",((T.HIS,"set the fore royal"),(T.HIS,"set the main royal")))
    for no in ("on second thoughts, stand on as we are","do not do it","never mind","leave her as she is","hold your course"): play("ask the captain may I tack ship?","Aye",then=(("captain","tell the officer "+no),))
