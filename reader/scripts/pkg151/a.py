from lib import *
how=sys.argv[1]
print('=== A/B',how)
w,v,h=two_frigates(); us=w.players
hs=h.people.find('the surgeon'); os_=w.people.find('the surgeon'); print('   ours',os_.name,'hers',hs.name, '| captains',w.people.captain.name,h.people.captain.name)
hl=h.people.find('the first lieutenant'); print('   her first lieutenant',getattr(hl,'name',None))
wo(w,'aboard: a letter from the port admiral to the first lieutenant, in the gunroom, sealed: "Aye."')
goes(w,'Lynx',hs.name,'the frigate'); print('   she came',wait(w,lambda: hs.hull==us.id and not h.dealings.boat.away))
goes(w,'Lynx',hl.name,'the frigate'); print('   he came',wait(w,lambda: hl.hull==us.id and not h.dealings.boat.away))
# the visitor writes/keeps something of hers, ours gives them a letter
ask(w,us,'the people',f'where is {hs.name}',f'give the letter from the admiral to {hl.name}'); w.run(30); print('   letters',letters(w))
ask(w,h,'the people','read the letter')
wo(w,'ship "Lynx": order send the boat to the frigate for the surgeon'); wait(w,lambda: not h.dealings.boat.away and h.dealings.boat is not None,3); wait(w,lambda: not h.dealings.boat.away)
print('   after her boat for the surgeon: hers in',hs.hull,'ours in',os_.hull)
t=w.clock.tick; print('  -- she',how); end(w,v,h,how); urgent(w,t,'gone|down|lost|people')
ask(w,us,'the people',f'where is {hl.name}',f'send for {hl.name}','where is the first lieutenant','read the letter','where is the surgeon',f'where is {hs.name}')
print('   letters',letters(w)); print('   registry by_home',{k:[(p.name,p.hull,p.where) for p in x] for k,x in w.registry.by_home.items() if k!=us.id}, w.registry.__dict__.get('lost_ships'))
wo(w,f'say as {hl.name}: Where is my ship?'); wo(w,f'say as {h.people.captain.name if h.people.people else "x"}: I am drowned.')
ask(w,us,'muster','the captain\'s list'); w.run(600)
ask(w,us,f'say to {hl.name}: your ship is gone',f'where is {hl.name}')
