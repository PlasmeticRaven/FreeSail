"""V64: the player visits another ship by the boat's errand and comes home: the words of his place and the eye. from a tree's root."""
import sys; sys.argv=sys.argv[:1]; src=open(__file__.rsplit("/",1)[0]+"/places.py").read().split('m=sys.argv[1]')[0]; exec(src)
from freesail.world.geo import destination
w=go("squadron"); w.run(120); own=w.own; w.submit("heave to"); w.run(900); v=[h for h in w.hulls.values() if h.ship.name=="Nimble"][0]; q=destination(own.position,90.0,300.0); v.vessel.position=q; v.__dict__["_position"]=q
me=K.players_person(w); eye(w,"ship")
for o in ("send the boat to the Nimble with me",f"send the boat to the Nimble with {me.name}"):
    t=w.submit(o); print("   ",o,"|",t.kind,t.text[:200])
    if t.kind!="order.rejected": break
for k in range(40):
    w.run(60)
    if me.hull!=own.id and me.aboard: break
eye(w,"aboard her"); w.run(1500); eye(w,"her boat gone home")
print("   ",w.submit("go to the galley").text[:90]); w.run(120); eye(w,"galley"); print("   ",w.submit("go to the quarterdeck").text[:90]); w.run(120); eye(w,"quarterdeck")
print("   ",w.submit("come aboard").text[:120]); 
for k in range(60):
    w.run(60)
    if me.hull==own.id and me.aboard: break
eye(w,"home"); 
