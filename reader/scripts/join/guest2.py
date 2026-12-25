# the visiting model captain: what each act is answered with, aboard the Amazon; then what became of the Lynx's deck
import os,sys; src=open(os.environ['S']+'/join/guest.py').read(); exec(src[:src.index("bid('GO')")])
from tests.test_people import _behind
def bid2(x):
    k=len(h.turns); h.add_word(x,'a word'); w.run(3)
    for t in h.turns[k:]:
        s=str(t.content)
        if 'tool_results' in s: print('  GUEST',x,'->',s[s.index("'result'"):][:420])
_old=act
def act2(last,_t):
    wd=str(last.get('word') or '') if isinstance(last,dict) else ''
    if 'HAND' in wd: return reply("",call("hand_over",note="Nothing in hand."))
    return _old(last,_t)
h.model=Fake([act2],loop=True)
bid2('GO')
for _ in range(90):
    w.run(60)
    if pope.hull and nm(w,pope.hull)=='Amazon' and pope.where!='boat' and not l.dealings.boat.away: break
print('has_deck',h.agent.has_deck,'| Lynx: who has the deck?',T(l.submit('who has the deck',actor=OFFICER),160),'| Amazon:',T(w.submit('who has the deck'),160))
for x in('HOW','WEIGH'): bid2(x)
_behind(a,pope.needs,awake=20); w.run(2)
bid2('SLEEP'); print('asleep',repr(pope.needs.asleep)); bid2('HAND'); print('has_deck',h.agent.has_deck,'| Lynx:',T(l.submit('who has the deck',actor=OFFICER),160),'| Amazon:',T(w.submit('who has the deck'),160)); bid2('SLEEP'); print('asleep',repr(pope.needs.asleep),pope.where)
for i in range(60):
    w.run(600)
    if not pope.needs.asleep: break
print('awake again at',w.clock.ship_time.strftime('%a %H:%M'),pope.where); bid2('HOME')
for _ in range(90):
    w.run(60)
    if pope.hull and nm(w,pope.hull)=='Lynx' and pope.where!='boat': break
print('home; has_deck',h.agent.has_deck,T(l.submit('who has the deck',actor=OFFICER),200)); bid2('HOW')
