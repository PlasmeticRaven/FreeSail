from lib import *
w,v,h=two_frigates(); us=w.players; hl=h.people.find('the first lieutenant')
goes(w,'Lynx',hl.name,'the frigate'); wait(w,lambda: hl.hull==us.id and not h.dealings.boat.away); end(w,v,h,'ends'); w.submit('go to the cabin'); w.run(5)
for k in range(2):
    ask(w,us,f'send for {hl.name}'); w.run(300); print('   he is',hl.where,hl.occupied_with if hasattr(hl,'occupied_with') else '')
