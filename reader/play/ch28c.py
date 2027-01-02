"""ch28c.py SHIP : begun by the chapter's line, plain sail set; what frees her of her sternway, one remedy to a game."""
from ch28 import *
s=sys.argv[1]
R={"shape the course first":(["steer west","set plain sail"],None),"steer west at 300":(["set plain sail"],["steer west"]),
 "take in the mizen":(["set plain sail"],["take in the mizzen lateen","steer west"]),"wear's own advice":(["set plain sail"],["take in the mizzen lateen","take in the mizzen topsail","take in the main topsail","take in the main course","scud"]),
 "box her off":(["set plain sail"],["box her off"]),"larboard course":(["set plain sail"],["steer southwest"]),"heave to, fill away":(["set plain sail"],["heave to","WAIT","fill away","steer west"]),"topsails first":(["set the jib","set the main topsail","steer west"],None)}
for n,(first,then) in R.items():
    w=begin(s); print("==",s,n); say(w,*first,n=120); w.run(1200); print("   at 20 min",st(w))
    for o in then or (): w.run(1200) if o=="WAIT" else say(w,o,n=200)
    w.run(600); a=st(w); w.run(1200); print("   ten minutes on",a,"| thirty",st(w))
for head in (270,293):
    w=begin(s,head=head); w.submit("set plain sail"); w.run(1200); print("== begun heading",head,"at 20 min",st(w))
w=begin(s,wind="0,10"); w.submit("set plain sail"); w.run(1800); print("== 10 knots, 293, at 30 min",st(w))
