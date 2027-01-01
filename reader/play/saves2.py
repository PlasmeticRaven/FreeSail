"""Reader A: a save made on one tree read on another, by the checkpoint and by both replays. It only plays and prints.
make TREE-dir out ; read TREE-dir in"""
import io, json, os, sys, re
sys.path.insert(0, os.getcwd())
from pathlib import Path
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ui import console as C
mode, where = sys.argv[1], Path(sys.argv[2]); where.mkdir(exist_ok=True)
def dig(w): return {h: (len(x.log), x.log.digest()[:12]) for h, x in w.hulls.items()}
def world():
    g={}
    class K(C.Console):
        def __init__(s,*a,**k): super().__init__(*a,**k); g['c']=s
        def run_interactive(s): pass
        def loop(s,q): pass
    old, C.Console = C.Console, K; out, sys.stdout = sys.stdout, io.StringIO(); inp, sys.stdin = sys.stdin, io.StringIO('')
    try: C.main(["--scenario","reader/play/voyage2.yaml","--saves",str(where/"s")])
    finally: C.Console=old; sys.stdout=out; sys.stdin=inp
    return g['c'].world
V = lambda s: ("me", s)
SC = {
 "letters": [420, ("world",'aboard the Lynx: a letter from Lord Hood to the captain, on the cabin table: "Off Ushant."'), ("lynx","go to the cabin"), ("lynx","take the first letter"), ("lynx","go on deck"),  V("go to the cabin"), V("take the first letter"), V("go on deck"), 30, V("send the boat to the Lynx with the captain"), 700, V("read the letter"), V("read the first letter"), V("give the letter to the captain"), V("the people"), 60, V("read the letter"), V("the letters"), 30, V("come aboard"), 900, V("my letters"), V("read the letter"), 60],
 "her captain's words": [420, ("lynx","the people"), ("lynx","my letters"), ("lynx","read the letter"), ("lynx","read the first letter"), 120, ("lynx","read the letter"), 60],
 "people across": [420, V("send the boat to the Lynx with the boatswain and the gunner"), 900, V("send the boat to the Lynx for the boatswain"), 1200, ("world",'person: "Mr Porter" goes on deck'), ("world",'say as Captain Munro: "Good day."'), V("fill away"), 2400, V("the people"), 60],
 "two sails' words": [420, V("recall the boat"), V("send the boat to the frigate with the purser"), 60, V("recall the boat"), V("hail the boat: come back"), 600, V("the boat"), 60],
}
def play(w, steps):
    said=[]
    for s in steps:
        if isinstance(s,int): w.run(s); continue
        who,t=s
        if who=="world": e=w.world_order(t)
        elif who=="me": e=w.submit(t)
        else:
            with w.as_hull(w.vessels.find("Lynx").crew): e=w.submit(t)
        said.append((w.clock.tick,t,e.kind,e.text[:160]))
    return said
def lines(w): return [(h,e.tick,e.kind,e.text) for h,x in w.hulls.items() for e in x.log]
if mode=="make":
    for name,steps in SC.items():
        w=world(); said=play(w,steps); p=where/(name.replace(" ","_").replace("'","")+".json"); replay.save_to_file(w,p)
        (where/(p.stem+".lines")).write_text(json.dumps([dig(w),lines(w)])); print("made",p.stem,w.clock.tick,dig(w))
        w.run(600); (where/(p.stem+".on")).write_text(json.dumps([dig(w),lines(w)]))
else:
    for p in sorted(where.glob("*.json")):
        d0,l0=json.loads((where/(p.stem+".lines")).read_text()); d1,l1=json.loads((where/(p.stem+".on")).read_text())
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS,"load, no checkpoint"):
            words=[]; how=road
            try:
                if road=="checkpoint": w,rep=replay.load_report(p,ship_factory); words=rep.words; how="load_report:"+rep.how
                elif road.startswith("load,"):
                    ck=p.with_suffix(".checkpoint"); ck2=[x for x in where.iterdir() if x.stem==p.stem and "checkpoint" in x.name]
                    for x in ck2: x.rename(str(x)+".away")
                    try: w,rep=replay.load_report(p,ship_factory)
                    finally:
                        for x in ck2: Path(str(x)+".away").rename(x)
                    words=rep.words; how="load_report:"+rep.how
                else: w=replay.replay(replay.load_file(p),ship_factory,road=road)
            except BaseException as x: print("  ",p.stem,"|",road,"|",type(x).__name__,str(x)[:400]); continue
            if w is None: print("  ",p.stem,"|",road,"| no world |",words[:4]); continue
            a=lines(w); l=[tuple(x) for x in l0]; miss=[x for x in l if x not in set(a)]; new=[x for x in a if x not in set(l)]
            same={h:list(v) for h,v in dig(w).items()}==d0
            w.run(600); b=lines(w); on={h:list(v) for h,v in dig(w).items()}==d1
            print("  ",p.stem,"|",how,"| same at the save:",same,"| 600 s on:",on)
            for x in words: print("        says:",x[:420])
            for x in miss[:5]: print("        - save:",str(x)[:330])
            for x in new[:5]: print("        + here:",str(x)[:330])
