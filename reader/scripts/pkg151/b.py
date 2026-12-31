from lib import *
print('=== D her boat away with two of hers when she founders')
w,v,h=two_frigates(); us=w.players; hs=h.people.find('the surgeon')
goes(w,'Lynx',hs.name,'the frigate'); w.run(int(sys.argv[1])); 
print('   he is: hull',hs.hull,'where',hs.where,'boat',h.dealings.boat.away, 'boats seen',[str(x.id) for x in w.vessels.vessels if getattr(x,'boat',False)])
t=w.clock.tick; end(w,v,h,'founders'); urgent(w,t); w.run(3600)
print('   left of hers:',[(p.name,p.role,p.hull,p.where,p.port) for p in w.registry.by_home.get(str(h.id),[])], 'boats',[str(x.id) for x in w.vessels.vessels if getattr(x,'boat',False)])
ask(w,us,'the people'); ask(w,us,f'where is {hs.name}',f'send for {hs.name}'); wo(w,f'say as {hs.name}: Pick us up!'); print('   letters',letters(w))
print('=== own boat up and down six times: registry persons',len(w.registry.persons()),end=' ')
for _ in range(6): w.submit('go to the boat'); w.run(60); w.submit('come aboard'); w.run(240)
print('->',len(w.registry.persons()),'dead homes',[k for k in w.registry.by_home if k not in w.hulls],w.registry.__dict__.get('lost_ships'))
