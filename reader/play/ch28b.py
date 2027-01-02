"""ch28b.py JOB : the polacre from the guide's own line, and with way on her."""
from ch28 import *
def times(w,order,done):
    t=w.clock.tick; e=w.submit(order); print("  >",t,order,"->",e.text[:260]); n=len(w.log)
    while w.clock.tick-t<1800:
        w.run(10); hit=[x for x in list(w.log)[n:] if x.kind.startswith(done)]
        if hit: break
    for x in list(w.log)[n:]:
        if x.kind.startswith(("ship.","evolution.fail","helm.order","sail.dipped")) or "stern" in x.text.lower(): print("      ",x.tick-t,x.kind,x.text[:170])
    print("   took",w.clock.tick-t,"s",st(w)); w.run(900); print("   after 15 min",st(w))
def go(s,wind,plain="set plain sail",first="steer west"):
    w=begin(s,wind=wind); w.submit(plain); w.submit(first); w.run(1200); print("  way, steering west:",st(w)); say(w,"full and by",n=90); w.run(900); print("  by the wind:",st(w)); return w
j=sys.argv[1]
if j=="start":   # the chapter's line as it stands, then the orders a player would try
    for s in ("polacre-of-war","polacre","brig","frigate-36"):
        print("==",s); w=begin(s); w.submit("set plain sail")
        for k in range(4): w.run(600); print("   ",w.clock.tick,st(w))
        say(w,"steer west",n=150); w.run(900); print("    steer west:",st(w)); say(w,"full and by",n=90); w.run(900); print("    full and by:",st(w))
if j=="startfb":
    for s in ("polacre-of-war","polacre","brig","frigate-36"):
        print("==",s); w=begin(s); w.submit("set plain sail"); w.run(900); say(w,"full and by",n=90); w.run(1200); print("   ",st(w)); say(w,"steer west",n=90); w.run(900); print("    steer west:",st(w))
if j in("polacre","polacre-of-war"):
    for wind in ("0,10","0,15","0,20"):
        print("==",j,wind); w=go(j,wind); times(w,"tack ship",("ship.tacked","evolution.failed","ship.wore")); times(w,"wear ship",("ship.wore","ship.worn","evolution.failed")); times(w,"heave to",("ship.hove_to","evolution.failed"))
if j=="xebecs":
    for s in ("xebec","merchant-xebec"):
        print("==",s); w=go(s,"0,15",first="steer west"); say(w,"heave to","shorten sail"); w=go(s,"0,15"); times(w,"tack ship",("ship.tacked","evolution.failed")); times(w,"wear ship",("ship.wore","ship.worn","evolution.failed")); w.run(300); say(w,"heave to"); 
    w=go("brig","0,15"); w=begin("merchant-xebec",wind="0,0.5"); say(w,"sweep her"); w=begin("polacre",wind="0,0.5"); say(w,"sweep her")
if j=="fast":
    for s in ("polacre","polacre-of-war"):
        for o in ("take in the main topsail and the main topgallant","take in the main topsail","lower the upper sails"):
            w=go(s,"0,15"); t=w.clock.tick; say(w,o,n=300); n=len(w.log); w.run(900); [print("     ",x.tick-t,x.kind,x.text[:170]) for x in list(w.log)[n:] if x.kind.startswith(("sail","evolution.step"))][:0]
