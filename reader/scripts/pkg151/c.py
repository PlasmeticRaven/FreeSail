from lib import *
how=sys.argv[1]
print('=== C ours aboard her',how)
w,v,h=two_frigates(); us=w.players; m=w.people.find('the master') or w.people.find('the first lieutenant'); print('   ours to go:',m.name,m.role)
ask(w,us,f'give the letter to {m.name}',f'send the boat to the Lynx with {m.name}'); print('   there',wait(w,lambda: m.hull==h.id and not us.dealings.boat.away)); print('   letters',letters(w))
ask(w,h,'the people'); ask(w,us,f'where is {m.name}','the people')
t=w.clock.tick; end(w,v,h,how); urgent(w,t)
ask(w,us,f'where is {m.name}',f'where is the {m.role}',f'send for {m.name}','the people','read the letter'); print('   he is: hull',m.hull,'where',m.where,'dead',m.dead,'aboard',m.aboard,'| letters',letters(w)); w.run(1800); ask(w,us,f'where is {m.name}',f'send the boat to the Lynx for {m.name}')
print('   holder of his post:',getattr(w.stations.holder(m.role),'name',None) if m.role else None)
