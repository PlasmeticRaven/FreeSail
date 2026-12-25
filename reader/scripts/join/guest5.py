# the Lynx's officer (a model) visits the Amazon; the player, her captain, tells the visitor to weigh; the officer goes home: whose anchor?
import os,sys; src=open(os.environ['S']+'/join/guest.py').read(); src=src[:src.index("from freesail.agents import Reply")]; exec(src)
from freesail.agents import Reply
say_=sys.argv[2] if len(sys.argv)>2 else 'tell'
def act(last,_t):
    wd=str(last.get('word') or '') if isinstance(last,dict) else ''
    if 'DO WEIGH' in wd: return reply("",call("submit_order",text='weigh'))
    if 'DO HOME' in wd: return reply("",call("submit_order",text='come aboard'))
    return Reply()
h=Harness(l,OFF(SamplingPolicy.in_lockstep(100000,'urgent','urgent'),world=l),Fake([act],loop=True),save=lambda x,y:None); h.model_name,h.door='fake','runner'; h.start(); w.run(2)
man=next(p for p in l.people.people if p.name==h.station.person)
def bid2(x):
    k=len(h.turns); h.add_word(x,'a word'); w.run(3)
    for t in h.turns[k:]:
        s=str(t.content)
        if 'tool_results' in s: print('  THE OFFICER',x,'->',s[s.index("'result'"):][:330])
def lv(): return [str(z)[:60] for z in (getattr(h.agent,'leaves',None) or [])]
print('officer',man.name,'has_deck',h.agent.has_deck); bid2('DO WEIGH')
r=l.submit(f'send the boat to the frigate with {man.name}',actor='the captain'); print('  sent by the Lynx\'s captain:',T(r,160))
for _ in range(90):
    w.run(60)
    if man.hull and nm(w,man.hull)=='Amazon' and man.where!='boat' and not l.dealings.boat.away: break
w.run(60); print('aboard',nm(w,man.hull),h.station.name)
if say_=='tell': P(w,f'tell {man.name} to weigh')
print('  leaves',lv()); bid2('DO WEIGH'); print('  Amazon anchored',a.at_anchor)
bid2('DO HOME')
for _ in range(90):
    w.run(60)
    if man.hull and nm(w,man.hull)=='Lynx' and man.where!='boat': break
print('home',nm(w,man.hull) if man.hull else None,h.station.name,'has_deck',h.agent.has_deck,'leaves',lv()); n=len(l.log); bid2('DO WEIGH'); w.run(1800)
print('  LYNX at anchor',l.at_anchor,[e.text[:140] for e in list(l.log)[n:] if 'eigh' in e.text][:4])
