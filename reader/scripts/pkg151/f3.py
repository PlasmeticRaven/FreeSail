from lib import *
print('=== F3 two of one name; her captain aboard us asked for as "the captain"')
w,v,h=two_frigates(); us=w.players; hs=h.people.find('the surgeon'); os_=w.people.find('the surgeon'); hs.name=os_.name
r=w.world_order(f'ship "Lynx": order send the boat to the frigate with the surgeon'); print('  ',r.text[:160]); wait(w,lambda: hs.hull==us.id and not h.dealings.boat.away); print('   hers aboard us',hs.hull==us.id)
wo(w,f'ship "Lynx": order send the boat to the frigate for {os_.name}'); wait(w,lambda: hs.hull==h.id or os_.hull!=us.id,60); print('   for',os_.name,': hers in',hs.hull,'| ours in',os_.hull)
