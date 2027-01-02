"""The xebecs and polacres by the player's guide, ch. 28. ch28.py SHIP : begun by the chapter's own console line, 15 knots."""
import io,os,sys,tempfile,math; sys.path.insert(0,os.getcwd())
from freesail.ui import console as C
def begin(ship,wind="0,15",head=293,extra=()):
    got={}
    class Keep(C.Console):
        def __init__(s,*a,**k): super().__init__(*a,**k); got["c"]=s
        def loop(s,q): pass
        def run_interactive(s): pass
    old,C.Console=C.Console,Keep; o,sys.stdout=sys.stdout,io.StringIO(); i,sys.stdin=sys.stdin,io.StringIO("")
    try: C.main([f"data/ships/{ship}.yaml","--seed","7","--wind",wind,"--heading",str(head),"--saves",tempfile.mkdtemp(),*extra])
    finally: C.Console=old; sys.stdout=o; sys.stdin=i
    return got["c"].world
def st(w):
    d=w.ship.dyn; return f"head {math.degrees(float(w.ship.heading))%360:.0f} u {float(getattr(d,'u',0))*1.9438:.2f} kn"
def say(w,*ts,n=560):
    for t in ts:
        e=w.submit(t); print("  >",w.clock.tick,t,"->",("REFUSED " if e.kind=="order.rejected" else "")+e.text[:n])
def until(w,secs,step=30,show=300,words=()):
    t0=w.clock.tick; n=len(w.log); k=0
    while w.clock.tick-t0<secs:
        w.run(step); k+=step
        if k%show==0: print("    ..",w.clock.tick,st(w))
    for e in list(w.log)[n:]:
        if e.kind.startswith(("evolution","manoeuvre","helm.steady","tack","wear","sail.shifted","lateen","hove","ship.hove","order.rej","sweep")) or any(x in e.text.lower() for x in words): print("      ",e.tick,e.kind,e.text[:200])
if __name__=="__main__":
    s=sys.argv[1]; kind=s.split("-")[0] if "merchant" not in s else "xebec"
    print("##",s); w=begin(s); print(st(w)); say(w,"what ship is this","the sails","set plain sail"); until(w,900); 
    say(w,"full and by"); until(w,1200); print("   by the wind:",st(w))
    say(w,"tack ship"); until(w,1500,words=("tack","lateen","shift")); say(w,"wear ship"); until(w,1500,words=("wear","lateen","shift"))
    if kind=="xebec": say(w,"wear ship and leave the lateens"); until(w,900,words=("lateen","wear")); say(w,"shift the foresail"); until(w,900,words=("shift","foresail"))
    say(w,"heave to"); until(w,1500,words=("heave","hove","main topsail"))
    w=begin(s); say(w,"set plain sail"); w.run(600); say(w,"reef the topsail","reef the main topsail","brace up sharp","shift the foresail"); until(w,600,words=("reef","shift","brac"))
    w=begin(s,wind="0,0.5"); say(w,"sweep her"); until(w,1500,words=("sweep",)); print("   in a calm:",st(w)); say(w,"in sweeps")
