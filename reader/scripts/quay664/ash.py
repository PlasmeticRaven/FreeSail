exec(open(__import__('os').environ['S']+'/qy/q.py').read())
if M=='a':
    w,s,b,him=quay(); st(w,s,him); q(w,'go ashore','where am I','the boat','where is the boat','the boats','go to the market','the prices','buy 2 casks of water','go to the inn','where am I','send the boat ashore','send the jolly boat ashore','go to the barge','go to the launch'); st(w,s,him); w.run(300); q(w,'where am I','go ashore','come aboard'); st(w,s,him); w.run(2400); st(w,s,him); t=w.clock.tick; q(w,'where am I','the boat'); print('-- again, by other words')
    for back in ('return aboard','go aboard','come aboard','go to the boat|come alongside','go to the boat|pull for the ship','go to the boat|come aboard','hire a waterman','go down to the boat','go back to the ship','go to the Amazon'):
        w.submit('go to the launch'); w.run(60); w.submit('pull for the quay'); w.run(2400); w.submit('go ashore'); print('  ashore:',him.where); w.run(600)
        for x in back.split('|'): q(w,x,n=170); w.run(5)
        w.run(3600); st(w,s,him)
        if him.where=='shore': w.submit('come aboard'); w.run(3000)
if M=='b':  # the ship goes off while he is ashore; a night ashore; another man of hers comes and goes
    w,s,b,him=quay(); w.run(8*3600); st(w,s,him); q(w,'where am I','the boat'); q(w,'come aboard'); w.run(3000); st(w,s,him); log(b,0,n=150,who='boat')
    print('-- she sails without him'); w,s,b,him=quay(); q(w,'weigh anchor','set the topsails','captain: bound for Plymouth'); w.run(5400); print('   ship off by nm %.1f'%(bd(b.position,s.position)[1]/1852),'at anchor',s.at_anchor); q(w,'come aboard'); st(w,s,him); w.run(5400); st(w,s,him); q(w,'where am I','pull for the quay'); w.run(3600); q(w,'go ashore')
if M=='c':  # boats of others with him; his lieutenant in the boat with him
    w=at_anchor_in(CARRICK_ROAD); s=w.own; him=w.people.captain; l=next(p for p in w.people.people if 'lieutenant' in p.role); w.submit('go to the launch'); w.run(60); b=w.own; e=w.world_order(f'person: "{l.name}" goes to the launch','t'); print(e.text[:200]); w.submit('pull for the quay'); w.run(2400); q(w,'go ashore',f'tell {l.name} to go ashore'); print('  ',l.name,l.hull,l.where); w.run(600); q(w,'come aboard'); w.run(3000); st(w,s,him); print('  ',l.name,l.hull,l.where)
    print('-- pulled by another to the quay: the errand boat with him ashore'); w=at_anchor_in(CARRICK_ROAD); s=w.own; him=w.people.captain; q(w,'go ashore'); w.run(3000); st(w,s,him); q(w,'go to the boat','come aboard'); w.run(3600); st(w,s,him)
if M=='beach':
    w=at_anchor_in(CARRICK_ROAD); s=w.own; him=w.people.captain; w.submit('go to the launch'); w.run(60); b=w.own; q(w,'pull for the E'); 
    for i in range(40):
        w.run(60)
        if b.ship.extra.get('aground') or (b.ship.extra['oars'].pulling_for or {}).get('landed'): break
    print(i,b.ship.extra.get('aground') and 'aground'); q(w,'where am I','go ashore','pull for the beach','pull for the shore'); w.run(1200); q(w,'go ashore','where am I'); st(w,s,him)
if M=='sunk':
    w,s,b,him=quay(sunk=True); st(w,s,him); q(w,'where am I','go to the market','the boat','send the boat ashore','the ship','go to the boat','come aboard','come alongside','pull for the NE'); w.run(900); st(w,s,him); q(w,'where am I'); log(b,0,n=170,who='boat')
