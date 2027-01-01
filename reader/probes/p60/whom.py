"""V56: a friend's signal read, then a stranger's answering light seen; `answer the signal`: to whom? From a tree's root."""
import sys; sys.path[:0]=[__file__.rsplit("/",1)[0]+"/../p54"]
from night import *
for hour in (23,11):
    w,c,t=scene(1.9,0,1,hour=hour,third=1.6); S.vessel_locker(t).lights="a stern lantern"
    c.crew.submit("make the signal to tack"); 
    for _ in range(14):
        w.run(60)
        if any(e.kind=="signal.read" for e in w.log): break
    kw={"light":"night"} if hour==23 and "light" in S.make_answer.__code__.co_varnames else {}
    S.make_answer(S.vessel_locker(t),S.load_books("basic"),t.id,int(w.clock.tick),"her",**kw); w.run(200)
    print(hour,[(e.tick,e.kind,e.text[:130]) for e in w.log if e.kind in("signal.read","signal.seen","signal.answered")]); print("   ->",w.submit("answer the signal").text)
