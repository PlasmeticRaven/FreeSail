# ruff: noqa
"""Who else comes while the watch is empty: a second officer with the deck, leave of his own; the player in the seat; another model; a model captain's telling; the officer's person hurt; a second closing after part was taken back. Then the same model again, and the saves of it by three roads."""
import sys,json,tempfile,traceback
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_session_kept as K
from freesail.agents.harness import Harness
def W(): w=K.Watch(Path(tempfile.mkdtemp())); return w,K._opened(K._closed(w),"the checkpoint")
def say(world,o):
    try: e=world.submit(o); print("   ",o,"->",e.kind,e.text[-210:])
    except Exception as x: print("   ",o,"RAISES",type(x).__name__,str(x)[:150])
def st(h): a=h.agent; return (a.has_deck,a.general,a.leaves_said())
def end(w,world,again=True):
    if again:
        try: h=K._again(world); print("    AGAIN",st(h),"|",[e.text for e in world.log if "takes the station again" in e.text][-1][-165:])
        except Exception as x: print("    AGAIN RAISES",type(x).__name__,str(x)[:300]); return
    world.run(120); p=w.tmp/"end.json"; K.replay.save_to_file(world,p)
    for road in ("the checkpoint","BY_TRANSCRIPT","BY_ACTS"):
        try:
            b=K._opened(p,road); print("     ",road,"digest",b.log.digest()==world.log.digest(),"held",{n:(st(h),h.agent.held_over) for n,h in b.agents.items()}=={n:(st(h),h.agent.held_over) for n,h in world.agents.items()})
        except Exception as x: print("     ",road,"RAISES",type(x).__name__,str(x)[:200])
def second(world,deck=True):
    s=Harness(world,K.make_station(world,"second officer",None),K.Fake([K.Reply()],loop=True)); s.save_fn=lambda *_:None; s.start(); return s
def scene(f):
    print("==",f.__doc__)
    try: f()
    except Exception as x: print("   RAISES"); traceback.print_exc(limit=-2,file=sys.stdout)
def a():
    "a second officer; the captain's words by the name of each, and with none"
    w,world=W(); s=second(world); say(world,"second officer, you have the deck"); print("    second",st(s),"first's over",world.agents[K.OFFICER].agent.held_over); say(world,"you may tack ship"); say(world,"you may not tack ship"); say(world,"I have the deck"); print("    second",st(s)); end(w,world)
def b():
    "a second officer seated without the deck: I have the deck; you may not work the ship"
    w,world=W(); s=second(world); say(world,"I have the deck"); say(world,"you may not work the ship"); print("    second",st(s)); end(w,world)
def c():
    "the player takes the seat of the watch, and leaves it"
    w,world=W(); say(world,"take the station of the officer of the watch"); say(world,"I take the watch"); print("    over",world.agents.get(K.OFFICER) and world.agents[K.OFFICER].agent.held_over); end(w,world)
def d():
    "part taken back, a second closing (saved and opened again), the rest taken back"
    w,world=W(); say(world,"you may not tack ship"); p=w.tmp/"two.json"; K.replay.save_to_file(world,p); world=K._opened(p,"BY_ACTS"); say(world,"I have the deck"); K.replay.save_to_file(world,p); world=K._opened(p,"the checkpoint"); print("   ",st(world.agents[K.OFFICER]),world.agents[K.OFFICER].agent.held_over); end(w,world)
def e():
    "stood down empty, and then again, and a word after it"
    w,world=W(); say(world,"stand down the officer of the watch"); say(world,"stand down the officer of the watch"); say(world,"I have the deck"); say(world,"you may not tack ship"); say(world,"tell the officer: do not tack ship on any account"); end(w,world)
def f():
    "the officer's own person hurt and below while nobody is at the station"
    w,world=W(); pp=world.people; o=next((p for p in pp.officers if getattr(p,"station","")==K.OFFICER or "first lieutenant" in str(getattr(p,"rank",""))),None) if hasattr(pp,"officers") else None; print("    person",getattr(o,"name",o)); 
    for n in ("hurt","wound"): print("   ",[x for x in dir(world.health) if n in x][:8] if hasattr(world,"health") else "no health")
def h2():
    "the second officer has the deck and leave to tack and the general authority; the captain's words with no name"
    w,world=W(); s=second(world); say(world,"second officer, you have the deck"); say(world,"second officer, you may tack ship"); say(world,"second officer, you may work the ship"); print("    second",st(s),"first",st(world.agents[K.OFFICER])); say(world,"you may not tack ship"); print("    second",st(s),"first",st(world.agents[K.OFFICER])); say(world,"you may not work the ship"); print("    second",st(s),"first",st(world.agents[K.OFFICER])); say(world,"stand down the officer"); print("    second",st(s),"first",st(world.agents[K.OFFICER])); 
def h3():
    "the same with the first officer seated and off watch (no closing)"
    w=K.Watch(Path(tempfile.mkdtemp())); world=w.g.world; say(world,"I have the deck"); s=second(world); say(world,"second officer, you have the deck"); say(world,"second officer, you may tack ship"); say(world,"second officer, you may work the ship"); print("    second",st(s),"first",st(world.agents[K.OFFICER])); say(world,"you may not tack ship"); print("    second",st(s),"first",st(world.agents[K.OFFICER])); say(world,"you may not work the ship"); print("    second",st(s),"first",st(world.agents[K.OFFICER]))
def g():
    "six hours of the game and a night's closing twice, the captain's word between"
    w,world=W(); world.run(3600); say(world,"you may not work the ship"); end(w,world)
if __name__=="__main__":
  for x in ([globals()[n] for n in sys.argv[1:]] or (a,b,c,d,e,f,g)): scene(x)
