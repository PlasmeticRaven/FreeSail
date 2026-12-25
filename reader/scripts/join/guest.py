# the Lynx's captain, a model, a visitor aboard the player's Amazon for a day and a night
import os,sys; src=open(os.environ['S']+'/h/v.py').read(); src=src[:src.index("DOOR=[")]; exec(src)
w,l=start(); a=w.first_hull; pope=l.people.captain; me=a.people.captain
turns=[]
def act(last,_t):
    if isinstance(last,dict):
        turns.append((w.clock.ship_time.strftime('%a %H:%M'),str(last.get('reason'))[:120]))
        wd=str(last.get('word') or '')
        for k,x in(('GO','send the boat to the Amazon with the captain'),('EAT','eat'),('DRINK','drink'),('WEIGH','weigh'),('HOW','how am i'),('HOME','come aboard')):
            if k in wd: return reply("",call("submit_order",text=x))
        if 'SLEEP' in wd: return reply("",call("stand_by",until="asleep below until called"))
    return Reply()
from freesail.agents import Reply
h=Harness(l,CAPT(SamplingPolicy.in_lockstep(100000,'urgent','urgent'),world=l),Fake([act],loop=True),save=lambda x,y:None); h.model_name,h.door='fake','runner'; h.start(); w.run(2)
def bid(x,n=5):
    k=len(turns); h.add_word(x,'a word'); w.run(n); print(' @',w.clock.ship_time.strftime('%a %H:%M'),x,'| turns',turns[k:],'|',[str(t.content)[:260] for t in h.turns[-3:] if t.role not in('data','assistant')][-1:]); st()
def st(): print('     ',' || '.join(f"{p.name} {nm(w,p.hull) if p.hull else '-'}/{p.where} asleep={getattr(p.needs,'asleep',None)!r} hand={getattr(p.needs,'by_hand',None)} ate={getattr(p.needs,'ate',None)}" for p in(me,pope)))
bid('GO')
for _ in range(90):
    w.run(60)
    if pope.hull and nm(w,pope.hull)=='Amazon' and pope.where!='boat' and not l.dealings.boat.away: break
st(); bid('HOW'); bid('EAT'); bid('DRINK'); bid('WEIGH')
P(w,'eat','how am i'); st(); w.run(3600*10); bid('EAT'); P(w,'eat'); from tests.test_people import _behind; _behind(a,pope.needs,awake=20); _behind(a,me.needs,awake=20); n0=len(a.log); w.run(2); bid('SLEEP'); print('  guest told',[str(t.content)[:900] for t in h.turns[-6:]]); P(w,'sleep'); st()
k=len(turns); awake=None
for i in range(72):
    w.run(600)
    s=(getattr(me.needs,'asleep',''),getattr(pope.needs,'asleep',''))
    if s!=awake: awake=s; print('   ',w.clock.ship_time.strftime('%a %H:%M'),'asleep: player',repr(s[0]),'guest',repr(s[1]))
print('   log in the night',[(str(e.ship_time)[11:16],e.kind,e.text[:140]) for e in list(a.log)[n0:] if e.severity.value=='urgent' or e.kind.startswith('needs')][:12]); print('   guest turns in the night',turns[k:][:12],len(turns)-k); st(); P(w,'how am i'); bid('HOW')
bid('HOME')
for _ in range(90):
    w.run(60)
    if pope.hull and nm(w,pope.hull)=='Lynx' and pope.where!='boat': break
st(); print('   visiting',bool(h.visiting)); bid('HOW'); bid('EAT'); bid('WEIGH',900); print('   Lynx at anchor',l.at_anchor)
