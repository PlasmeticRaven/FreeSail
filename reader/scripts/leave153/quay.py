# ON THE OLDER TREE: the player landed at Falmouth from the player's own ship, follows a brig in the road from the quay, and gives her officer leave; by typed orders
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents.agent import officer
from freesail.core import replay
from tests.test_orders_places import in_falmouth,until
w=in_falmouth(); me=w.people.captain; T=lambda e:e.kind+' '+' '.join(e.text.split())[:260]
p=w.position; print(T(w.world_order(f'ship: a merchant brig "X" of Britain at {int(p.lat_deg)} {(p.lat_deg%1)*60-0.15:.2f} N {int(-p.lon_deg)} {(-p.lon_deg%1)*60:.2f} W, bound for Plymouth'))); print(T(w.world_order('ship "X": intent bound for Plymouth'))); w.run(61); w.world_order("ship \"X\": order heave to for a day"); b=w.vessels.find('X'); x=b.crew; print('X',x and x.shape,b.position,x and [(q.id,q.name) for q in x.people.people][:2],me.id)
h=Harness(x,officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=x),Fake([],when_done=reply("",call("stand_by",until="eight bells"))),save=lambda a,b:None); h.model_name,h.door='the fake','runner'; h.start(); w.run(60)
w.follow('X'); print(T(w.submit('you may tack ship'))); w.run(10); w.follow('the ship')
print(T(w.submit('go ashore'))); until(w,lambda:me.where=='shore' and not w.players.dealings.boat.away); w.follow('X'); print('he is',me.where,'following',w.own.ship.name); print(T(w.submit('you may heave to'))); w.run(60); print('leave',[str(g) for g in h.agent.grants],list(h.agent.told)); replay.save_to_file(w,sys.argv[1])
