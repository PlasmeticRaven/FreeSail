import os; src=open(os.environ['S']+'/h/p2.py').read(); exec(src[:src.index("def two():")])
def hs_of(w):
    from freesail.agents.harness import harnesses_of
    return {h.station.person:h for _,h in harnesses_of(w)}
def st(w,p):
    h=hs_of(w).get(p.name); return None if h is None else (nm(w,h.world.id),h.station.name,h.agent.state,'visiting' if h.visiting else 'home')
def say(w,p,x):
    h=hs_of(w)[p.name]; t=T(tools.call(h.world,h.station.name,'submit_order',{'text':x}),260); print('  >>',p.name,st(w,p),'|',x,'->',t); return t
def nlog(w,n=0): return {k:len(h.log) for k,h in H(w).items()}
def stations(w,c): print('     stations',{s:st(w,p) for s,p in c.items()})
KK=('person','boat','order.rej','moved','visit','waterman','station','agent.')
def model_trip():
    w=port(); c=caps(w); [model(h) for h in by(w).values()]; lg=Log(w); visit(w,['Lynx']); p=c['Lynx']; w.run(60); lg.new(KK); stations(w,c)
    say(w,p,'go ashore'); watch(w,120,lg); stations(w,c); say(w,p,'where am i'); say(w,p,'come aboard'); watch(w,120,lg); stations(w,c); say(w,p,'where am i'); say(w,p,'come aboard'); watch(w,60,lg); stations(w,c); say(w,p,'set the royals'); print('lost',lost(w))
def model_sails():
    w=port(); c=caps(w); [model(h) for n,h in by(w).items() if n!=w.ship.name]; lg=Log(w); visit(w,['Lynx']); p=c['Lynx']; w.run(60)
    say(w,p,'go ashore'); watch(w,120,lg); w.submit('weigh')
    for i in range(16):
        w.run(900)
        if w.dealings.in_port() is None: break
    lg.new(); print('  host in port',w.dealings.in_port(),'his own ship in',by(w)['Lynx'].dealings.in_port().id); stations(w,c)
    for x in('where am i','come aboard','hire a waterman','send the boat ashore for me','hail the Lynx'): say(w,p,x)
    for x in(f'send the boat ashore for {p.name}','send the boat ashore for the captain','send the boat to Falmouth to fetch the captain'): print('   Lynx officer:',x,'->',T(by(w)['Lynx'].submit(x,actor=OFFICER),200))
    watch(w,120,lg,60); print(where(w)); say(w,p,'come aboard'); 
def model_refused():
    w=port(); c=caps(w); [model(h) for n,h in by(w).items() if n!=w.ship.name]; lg=Log(w); visit(w,['Lynx','Swift']); w.run(60); lg.new(KK)
    print('   host',T(w.submit('beat to quarters'))); w.run(600); w.submit('go to the cabin'); w.run(60); lg.new(KK); print(where(w)); stations(w,c)
    a=nlog(w); say(w,c['Lynx'],'go ashore'); print('   ',where(w),'boat',w.dealings.boat.away); 
    from freesail.orders.errors import OrderError
    r=w.ship.extra['evolutions']; own=r.start
    if not w.dealings.boat.away:
        pass
    def busy(*a,**k): raise OrderError('The hands are at quarters.')
    r.start=busy
    if not w.dealings.boat.away:
        for s in('Lynx','Swift'): say(w,c[s],'go ashore'); print('   ',where(w),'boat',w.dealings.boat.away,w.dealings.boat.people); lg.new(KK); stations(w,c)
        print('  host go ashore',T(w.submit('go ashore'))); print('   ',where(w))
        say(w,c['Lynx'],'where am i')
    r.start=own; w.run(60); lg.new(KK)
def patched_refused():
    from freesail.orders.errors import OrderError
    w=port(); c=caps(w); [model(h) for n,h in by(w).items() if n!=w.ship.name]; lg=Log(w); visit(w,['Lynx','Swift']); w.submit('go to the cabin'); w.run(60); lg.new(KK); print(where(w)); stations(w,c)
    r=w.ship.extra['evolutions']; own=r.start
    def busy(*a,**k): raise OrderError('The hands are at quarters.')
    r.start=busy
    for s in('Lynx','Swift'): say(w,c[s],'go ashore'); print('   ',where(w),'boat',w.dealings.boat.away,w.dealings.boat.people); lg.new(KK); stations(w,c)
    print('  host go ashore',T(w.submit('go ashore'))); print('   ',where(w)); r.start=own
    say(w,c['Lynx'],'go ashore'); watch(w,120,lg); r.start=busy; say(w,c['Lynx'],'come aboard'); print('   ',where(w)); r.start=own; say(w,c['Lynx'],'come aboard'); watch(w,120,lg); stations(w,c); print('lost',lost(w))
def saves():
    for road in('checkpoint','replay'):
      for when in(120,1500,2700):
        w=port(); c=caps(w); M.put_aboard(w,c['Lynx'],w.own,'quarterdeck'); M.put_aboard(w,c['Swift'],w.own,'quarterdeck'); w.run(60)
        M.go_ashore(w,c['Lynx']); M.by_waterman(w,c['Swift']); w.run(when)
        if road!='checkpoint': continue
        x,how=reload(w,road); a,b=where(w),where(x); print(road,how,when,'same',a==b,b); lgx=Log(x); watch(x,120,lgx); c2=caps(x); do(x,0,lambda:M.come_aboard(x,c2['Lynx']),'come aboard'); do(x,0,lambda:M.by_waterman(x,c2['Swift']),'waterman'); watch(x,120,lgx); print('   end',where(x),'lost',lost(x))
for n,f in dict(model_trip=model_trip,model_sails=model_sails,model_refused=model_refused,patched_refused=patched_refused,saves=saves).items(): S_(n,f)
