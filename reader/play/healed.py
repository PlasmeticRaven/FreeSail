"""healed.py make|read|now: a loan refused while the boat is out; a save of it made on the parent and opened here; a prize manned after it."""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import prizein as Z
from hands import *; from beside_of import beside
from freesail.api.session import ship_factory
S="/tmp/claude-0/s/268865888708/scratchpad/marked.json"
def men(w): return [x for x in w.submit("the people").text.split(". ") if "hands of" in x]
def begin():
    w,v,j=beside("a merchant brig","Fly","France"); h=w.position; dm=lambda x,a,b:f"{int(abs(x))} {(abs(x)-int(abs(x)))*60:.2f} {a if x>=0 else b}"
    w.world_order(f'ship: a frigate "Juno" of Britain at {dm(h.lat_deg-0.003,"N","S")} {dm(h.lon_deg,"E","W")}, bound for Falmouth, intent: bound for Falmouth'); w.world_order('ship "Juno": order come to an anchor'); w.run(600); w.world_order('ship "Juno": under the orders of the ship'); return w
def refuse(w):
    o(w,"send the boat ashore"); w.run(60)
    for _ in range(4): o(w,"send the boat to the Juno with fifty hands")
    w.run(60)
def after(w,read=True):
    print("   books",Z.books(w)); 
    if read: print("   our list:",men(w),"|",Z.books(w))
    w.run(7000); o(w,"send the boat to the Juno with 250 hands"); o(w,"send the boat to the Juno with fifty hands"); w.run(9000); print("   lent",Z.books(w)); o(w,'ship "Fly": a prize of the Amazon',True); w.run(300); o(w,"the prize"); print("   prize",Z.books(w)); o(w,"send the boat to the Juno for our hands"); w.run(9000); o(w,"send the boat to the Fly for our hands"); w.run(3000); print("   home",Z.books(w),men(w),"twice",len(count(w)[2]))
c=sys.argv[1]
if c=="make": w=begin(); refuse(w); print(Z.books(w)); replay.save_to_file(w,S)
if c=="now": w=begin(); refuse(w); after(w)
if c=="read":
    for road in ("checkpoint",replay.BY_ACTS):
      for read in (True,False):
        w=replay.load_report(S,ship_factory)[0] if road=="checkpoint" else replay.replay(replay.load_file(S),ship_factory,road=road); print("==",road,"the list read first" if read else "the list not read"); after(w,read)
