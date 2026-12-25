# a day and a night as a visitor aboard the Lynx, minute by minute; then home. mode: game | model (her captain)
import os,sys; src=open(os.environ['S']+'/h/v.py').read(); src=src[:src.index("DOOR=[")]; mode=sys.argv[1]; exec(src)
ex=open(os.environ['S']+'/h/t.py').read(); 
if mode=='game': w,l,_h=aboard(); a=w.first_hull
else:
    w,l=start(); a=w.first_hull; model(l); P(w,'send the boat to the frigate with the captain')
    for _ in range(90):
        w.run(60)
        if not a.dealings.boat.away: break
me=caps(w)['Amazon']; pope=caps(w)['Lynx']; wh(w)
def st(p):
    n=p.needs; return f"{p.name} {nm(w,p.hull) if p.hull else '-'}/{p.where} asleep={getattr(n,'asleep','')!r} hand={getattr(n,'by_hand',None)} ate={getattr(n,'ate',None)} drank={getattr(n,'drank',None)} rest={getattr(n,'rest',getattr(n,'awake',None))}"
print({k:v for k,v in vars(me.needs).items()} if me.needs else None)
logs={h.ship.name:len(h.log) for h in (a,l)}
def news(tag=''):
    for h in(a,l):
        for e in list(h.log)[logs[h.ship.name]:]:
            if e.kind.startswith(('needs','person')) or e.severity.value=='urgent' or any(k in e.text for k in('asleep','wakes','woke','turn in','tired','hungry','Bowen','Pope')): print('     log',h.ship.name,w.clock.ship_time.strftime('%d %H:%M'),e.kind,f'[{e.actor}]',e.text[:150])
        logs[h.ship.name]=len(h.log)
def tick(h_): 
    for _ in range(int(h_*6)): w.run(600); news()
def T_(x): print('  @',w.clock.ship_time.strftime('%a %H:%M'),end=' '); P(w,x)
T_('eat'); T_('drink'); T_('how am i'); print('   ',st(me),'\n   ',st(pope)); tick(6)
T_('eat'); T_('drink'); T_('eat'); tick(5.5); T_('how am i'); T_('sleep'); print('   ',st(me),'\n   ',st(pope))
s0=st(me); 
for i in range(12*6):
    w.run(600); news()
    if st(me).split(' ate=')[0]!=s0.split(' ate=')[0]: print('   changed at',w.clock.ship_time.strftime('%a %H:%M'),st(me)); s0=st(me); 
    if me.needs is not None and not me.needs.asleep: break
T_('how am i'); T_('eat'); T_('drink'); print('   ',st(me),'\n   ',st(pope)); 
T_('come aboard')
for _ in range(120):
    w.run(60); 
    if me.hull and nm(w,me.hull)=='Amazon' and me.where!='boat': break
news(); wh(w); T_('where am i'); T_('how am i'); T_('eat'); T_('sleep'); print('   ',st(me),'\n   ',st(pope)); w.run(600); T_('heave the log'); T_('how am i'); print('   ',st(me),'\n   ',st(pope)); print('visits: needs of both kept once?',[(h.ship.name,[(p.name) for p,_ in h.needs.stationed()] if hasattr(h,'needs') else None) for h in(a,l)])
