from lib import *
# our boat sent for one (or two) of hers; she founders while the boat is: going / there / coming home
print('=== R rescue, she founders with our boat',sys.argv[1])
w,v,h=two_frigates(); us=w.players; hl=h.people.find('the first lieutenant'); hs=h.people.find('the surgeon'); cap=h.people.captain
ask(w,us,f'send the boat to the Lynx for {hl.name} and {hs.name}'); b=us.dealings.boat
when=sys.argv[1]
if when=='going': wait(w,lambda: b.stage in('out','away','pulling','going') if hasattr(b,'stage') else True,1); w.run(240)
else: wait(w,lambda: hl.hull!=h.id,400)
print('   boat',{k:x for k,x in vars(b).items() if x not in (None,False,'',[],{},0)} )
print('   he: hull',hl.hull,'where',hl.where)
t=w.clock.tick; end(w,v,h,'founders'); 
print('   home',wait(w,lambda: not us.dealings.boat.away,400)); urgent(w,t,'boat|gone|Newton|Watkins|launch')
for p in(hl,hs): print('  ',p.name,'hull',p.hull,'where',p.where,'in the world',any(p is q for q in w.registry.persons()))
ask(w,us,f'where is {hl.name}',f'where is {hs.name}',f'send for {hl.name}'); print('   boat now',us.dealings.boat.away)
ask(w,us,'send the boat to the Lynx')
