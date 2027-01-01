# ruff: noqa
"""The pair, 153's group A joined with 152's: a station kept with its door gone, a yes to it, the game closed and opened again; the captain below while the deck is held over; and the twin to whom none of it happened."""
import sys,tempfile,json
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K
OFF=K.OFFICER
def W(): w=K.Watch(Path(tempfile.mkdtemp())); return w
def sub(w,o,a="captain"): e=w.submit(o,actor=a); print(f"    {o!r} -> {e.text[-200:]}"); return e
def st(h): a=h.agent; return dict(deck=a.has_deck,general=a.general,leaves=a.leaves_said(),released=a.released,nobody=getattr(a,"nobody_there",None),over=a.held_over and bool(a.held_over["deck"]))
def roads(world,tmp,n):
    p=tmp/f"{n}.json"; K.replay.save_to_file(world,p); out=[]
    for r in ("the checkpoint","BY_TRANSCRIPT","BY_ACTS"):
        b=K._opened(p,r); out.append((r,b.log.digest()==world.log.digest(),st(b.agents[OFF])==st(world.agents[OFF])))
    print("   saved and opened:",out)
def scene(n,before,between):
    print("==",n); w=W(); world=w.g.world
    for o in before:
        if o=="gone": w.b.close(); w.desk.close_harbour_mcp(w.launch,by_itself=True); print("    the session gone: kept",w.desk._is_kept(w.seat))
        elif isinstance(o,int): w.g.driver.tick(o)
        elif isinstance(o,tuple): w.b.serve("say",{"text":"Sir."}); print("    his own tool:",K.read_whole(w.b,w.b.serve("submit_order",{"text":o[1]}))[:120].replace("\n"," "))
        else: sub(world,o)
    print("   ",st(w.h)); p=K._closed(w); world=K._opened(p,"the checkpoint"); print("    closed, opened:",st(world.agents[OFF]))
    for o in between: world.run(o) if isinstance(o,int) else sub(world,o)
    h=K._again(world); print("    seated again:",st(h),"|",[e.text for e in world.log if "takes the station again" in e.text][-1][-150:]); world.run(5); print("    five seconds on:",st(h)); sub(world,"go below"); print("   ",st(h)); roads(world,w.tmp,"end")
Q=("his","ask the captain may I set the royals?")
if __name__=="__main__": scene("gone, and a yes to him",["I have the deck",Q,"gone",1,"tell the officer Aye"],[])
if __name__=="__main__": scene("gone, and the captain below",["I have the deck","gone",1,"go below"],["come on deck"])
if __name__=="__main__": scene("a yes while he sits there, closed, the captain's no with nobody there",["I have the deck",Q,"tell the officer Aye"],["tell the officer: No, wait"])
if __name__=="__main__": scene("a yes said with nobody there after the opening",["I have the deck",Q],["tell the officer Aye"])
if __name__=="__main__": scene("the captain below, with the deck held over for him",[],["go below",60,"come on deck"])
if __name__=="__main__": scene("the captain turns in, with the deck held over, and takes it back",[],["go below","I have the deck"])
