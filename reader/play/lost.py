import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
def s(w,*t):
    for x in t: e=w.submit(x); print("   ",x,"->",e.text[:250])
for ship,b in (("frigate-36","the jolly boat"),("merchant-brig","the jolly boat"),("merchant-brig","the long-boat")):
    w=F.begin("b-"+ship); w.run(480); print("==",ship,": an errand away with a man in her, then",b); who="the boatswain" if ship[0]=="f" else "the mate"
    s(w,f"send the boat to the merchant brig with {who}"); w.run(60); s(w,"the boat",f"go to {b}","go to the boat","tow her with the boat",f"veer {b} astern",f"hoist out {b}"); w.run(3000); s(w,"the boat",f"go to {b}","come alongside"); w.run(60)
    print("  -- cut adrift, then",b); s(w,"cut the boat adrift","the boat",f"go to {b}","go to the boat","tow her with the boat","send the boat to the merchant brig with "+who)
