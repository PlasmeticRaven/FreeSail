import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
def s(w,*t):
    for x in t: e=w.submit(x); print("   ",x,"->",e.text[:260])
for ship,a,b in (("frigate-36","the launch","the jolly boat"),("topsail-schooner","the long-boat","the yawl"),("merchant-brig","the jolly boat","the long-boat")):
    w=F.begin("c-"+ship); w.run(120); print("==",ship,": the boat towing, another asked for")
    s(w,"tow her with the boat"); w.run(300); s(w,f"go to {b}",f"go to {a}","send the boat to the merchant brig","send the boat ashore",f"veer {b} astern",f"cut {b} adrift","go to the boat","the boat","the boat alongside","the boat")
    w=F.begin("b-"+ship); w.run(480); print("==",ship,": the boat on an errand, another asked for")
    s(w,"send the boat to the merchant brig"); w.run(60); s(w,"the boat",f"go to {b}",f"go to {a}","tow her with the boat",f"veer {b} astern"); w.run(3000); s(w,"the boat",f"go to {b}","come alongside")
    w.run(60); print("==",ship,": a boat lost, another asked for"); e=w.world_order("aboard: the boat gone adrift"); print("   ",e.text[:200]); s(w,"the boat",f"go to {b}",f"go to {a}","tow her with the boat","the boats")
