import os; src=open(os.environ['S']+'/h/p3.py').read(); exec(src[:src.index("def model_trip():")])
def sail_away(w):
    w.submit('weigh')
    for i in range(16):
        w.run(900)
        if w.dealings.in_port() is None: break
    print('  host in port',w.dealings.in_port(),'position',w.position)
def cap():
    w=port(); c=caps(w); [model(h) for n,h in by(w).items() if n!=w.ship.name]; lg=Log(w); visit(w,['Lynx']); p=c['Lynx']; w.run(60); lg.new(())
    for x in('go ashore','hand over the deck','hand the deck to the first lieutenant','go ashore','hire a waterman'): say(w,p,x)
    watch(w,120,lg); stations(w,c)
    for x in('where am i','look round','go ashore','come aboard'): say(w,p,x)
    watch(w,120,lg); stations(w,c); say(w,p,'hire a waterman'); watch(w,120,lg)
    print('-- now the host sails, the visitor ashore'); sail_away(w); lg.new(); print(where(w)); say(w,p,'where am i')
    for x in('come aboard','hire a waterman'): say(w,p,x)
    watch(w,120,lg); print(where(w)); stations(w,c)
    print('   Lynx officer:',T(by(w)['Lynx'].submit(f'send the boat ashore for {p.name}',actor=OFFICER),200)); watch(w,120,lg); print('END',where(w)); say(w,p,'where am i')
def lieut():
    w=port(); [model(h,OFF) for n,h in by(w).items() if n!=w.ship.name]; l=by(w)['Lynx']; from freesail.agents.harness import harnesses_of
    h=next(h for u,h in harnesses_of(w) if u is l); p=next(p for p in l.people.people if p.name==h.station.person); mine=next(q for q in w.people.people if q.id==p.id); lg=Log(w); M.put_aboard(w,p,w.own,'quarterdeck'); w.run(60); lg.new(())
    pr=lambda: print('    ',p.name,p.id,nm(w,p.hull) if p.hull else 'NO SHIP',p.where,'| host\'s',mine.name,nm(w,mine.hull) if mine.hull else 'NO SHIP',mine.where,'|',st(w,p))
    pr()
    for x in('go ashore','come aboard','come aboard'):
        say(w,p,x); watch(w,120,lg); pr()
    if p.hull and nm(w,p.hull)=='Lynx': M.put_aboard(w,p,w.own,'quarterdeck'); w.run(60)
    say(w,p,'hire a waterman'); watch(w,120,lg); pr(); sail_away(w); lg.new()
    for x in('where am i','come aboard','hire a waterman'): say(w,p,x); 
    watch(w,120,lg); pr()
def player():
    # the player as the visiting captain
    from freesail.agents.seat import seat_player
    w=port(); c=caps(w); l=by(w)['Lynx']; lg=Log(w)
    r=do(w,0,lambda:w.submit('send the boat to the Lynx with the captain'),'player: to the Lynx'); watch(w,60,lg); print(where(w)); print('player hull',w.players.ship.name)
    for x in('where am i','go ashore'): print('  player:',x,'->',T(w.submit(x),250))
    watch(w,120,lg)
    for x in('where am i','come aboard'): print('  player:',x,'->',T(w.submit(x),250))
    watch(w,120,lg)
    for x in('where am i','hire a waterman'): print('  player:',x,'->',T(w.submit(x),250)); 
    watch(w,120,lg); print(where(w))
for n,f in dict(cap=cap,lieut=lieut,player=player).items(): S_(n,f)
