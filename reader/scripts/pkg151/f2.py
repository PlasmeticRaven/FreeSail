from lib import *
print('=== F2 ours aboard her, her man of the same post there')
w,v,h=two_frigates(); us=w.players; om=w.people.find('the master'); hm=h.people.find('the master')
ask(w,us,f'send the boat to the Lynx with {om.name}'); print('   ours there',wait(w,lambda: om.hull==h.id and not us.dealings.boat.away))
for q in sys.argv[1:]:
    ask(w,us,f'send the boat to the Lynx for {q}'); wait(w,lambda: om.hull==us.id or hm.hull==us.id,120); wait(w,lambda: not us.dealings.boat.away,80); print(f'   for "{q}": ours in',om.hull,'| hers in',hm.hull)
