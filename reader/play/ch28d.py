from ch28 import *
for s,wd in (("polacre-of-war","0,15"),("polacre","0,15"),("tartane","0,15"),("corvette-20","0,12"),("xebec","0,15")):
    w=begin(s,wind=wd,head=270); w.submit("set plain sail"); o=[]
    for k in range(4): w.run(900); o.append(st(w))
    print(s,wd,o); sys.stdout.flush()
w=begin("polacre-of-war",head=270); w.submit("set plain sail"); w.run(1200); say(w,"tack ship",n=120); w.run(900); print(st(w),[e.text for e in w.log if e.kind=="ship.tacked"])
