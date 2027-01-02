"""A consort in company, and a head comes between. land3.py anchor|round|chase|..."""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from land import *; from land2 import SQ,go,st
c=sys.argv[1] if __name__=='__main__' else ''
def hl(w,n,since=0,kinds=("captain","squadron","signal","lookout.sail","station","helm.set"),most=40):
    h=next((h for h in w.hulls.values() if h.ship.name==n),None); L=[e for e in (h.log if h else []) if e.tick>=since and e.kind.startswith(kinds)]; print("   ##",n,"her log:"); [print("      ",e.tick,e.kind,e.text[:170]) for e in L[:most]]
MED=lambda at,h=90:("Medusa","frigate","britain",at,"in company with the ship","cruise off the Lizard within 10 miles",h,", squadron: channel")
if c.startswith("anchor"):
    for at,h in (((50.120,-4.965),90),((50.120,-5.000),90)):
        w=begin("c1",(50.149,-5.032),(0,12),[MED(at,h)],orders=("let go the best bower",),extra=SQ); print("== at",at,where(w))
        for k in range(8): w.run(1800); print("   ..",w.clock.tick,where(w),st(w))
        print([ (e.tick,e.text[:110]) for e in w.players.log if e.kind.startswith(("squadron","lookout.sail"))][:12]); hl(w,"Medusa",most=16)
if c=="round":  # the two of them round the Lizard from the west, she a mile and a half astern of us
    w=begin("c2",(49.945,-5.235),(300,13),[MED((49.955,-5.29),100)],orders=("set plain sail","steer east"),head=90,extra=SQ); print("==",where(w)); w.run(1500); say(w,"steer north by east")
    for k in range(10):
        run(w,900); print("   ..",w.clock.tick,where(w),st(w)); 
        if k==4: say(w,"heave to")
    hl(w,"Medusa",most=25)
def short(w,n,since=0):
    h=next((h for h in w.hulls.values() if h.ship.name==n),None); last=None
    print("   ##",n,"her log, each new word:")
    for e in (h.log if h else []):
        if e.tick<since or not e.kind.startswith(("captain.state","squadron","station","lookout.sail","land","ship.")): continue
        k=(e.kind,e.text[:60] if not e.kind.startswith("station") else "")
        if e.kind=="station.kept": last=k if last is None or last[0]!="station.kept" else last
        if k!=last or e.kind=="station.kept" and not globals().setdefault("_K",set()).__contains__((id(w),e.tick//1800)) and not _K.add((id(w),e.tick//1800)): print("      ",e.tick,e.kind,e.text[:200])
        last=k
if c in("into","convoy"):  # we lead into Falmouth and anchor in Carrick Road; she follows in company
    other=MED((50.100,-4.955),300) if c=="into" else ("Nancy","merchant brig","britain",(50.100,-4.955),"in company with the ship","bound for Falmouth",300,", under_the_orders_of: the ship")
    for gap in ((50.100,-4.955),(50.105,-4.930),(50.095,-4.980)):
        o=list(other); o[3]=gap
        w=begin("i1",(50.118,-5.033),(250,13),[tuple(o)],orders=("set plain sail","steer north"),head=0,extra=SQ if c=="into" else ""); print("== she at",gap,where(w)); [w.run(60) for _ in range(40) if w.position.lat_deg<50.149]; w.run(0); say(w,"let go the best bower"); w.run(300); print("  we are",w.position.lat_deg,w.position.lon_deg,[e.text[:80] for e in w.players.log if "round" in e.text or "nchor" in e.text][-2:])
        for k in range(10): w.run(1200); print("   ..",w.clock.tick,where(w),st(w))
        print("  our deck:",[(e.tick,e.text[:120]) for e in w.players.log if e.kind.startswith(("squadron","lookout.sail")) and "ilot" not in e.text][:14]); short(w,o[0])
if c in("sent","senteast"):
    for wind in ((0,12),(250,13)):
        w=begin("s1",(50.149,-5.032),wind,[MED((50.118,-5.005))],orders=("let go the best bower",),extra=SQ); w.run(60); print("== wind",wind,where(w)); go(w,"Medusa","east")
        for k in range(10): w.run(1500); print("   ..",w.clock.tick,where(w),st(w))
        print("  our deck:",[(e.tick,e.text[:120]) for e in w.players.log if e.kind.startswith(("squadron","lookout.sail")) and "ilot" not in e.text][:14]); h=next(h for h in w.hulls.values() if h.ship.name=="Medusa"); p=None
        for e in h.log:
            q=(e.kind,e.text[:45])
            if e.kind.startswith(("captain.state","station","squadron","lookout.sail_lost","ship.aground","helm.set")) and q!=p and e.tick>1700: print("      ",e.tick,e.kind,e.text[:190])
            p=q if e.kind.startswith("station") else p
