from lib import *
from lib import _officer_seated
from freesail.world.needs import needs_of
def tired(w): w.needs.take_in_hand(w.people.captain); needs_of(w.people.captain).awake_h=18.0
def notices(h): return [str(t.content)[:160] for t in h.turns if 'gives you the deck' in str(t.content) or 'you have the deck' in str(t.content).lower()]
def go(title,seat,*orders):
    print('##',title,'| seated' if seat else '| nobody seated'); w=world_at(); h=_officer_seated(w) if seat else None; w.run(5); tired(w)
    for o in orders:
        t0=len(w.log)
        if callable(o): o(w,h); continue
        if isinstance(o,int): w.run(o); txt=f'({o} s pass)'; r=''
        else: e=w.submit(o); w.run(3); txt=o; r=e.text[:230]
        gave=[x.text[:170] for x in list(w.log)[t0:] if x.kind in('ship.command_devolved','agent.deck','captain.woken','person.woke') or 'deck' in x.text.lower() and x.text[:60] not in r]
        c=w.people.captain
        print(f"   {txt[:46]:46s} -> {r} [deck: {'officer' if h and h.agent.deck else '-'} {getattr(w,'captain_is','')}| captain {c.where}{' asleep' if needs_of(c).asleep else ''}]"); [print('          log:',g) for g in gave if g[:60] not in r][:4]
    if h: 
        w.run(70); n=[i for i,t in enumerate(h.turns) if 'gives you the deck' in str(t.content)]; print('   told of a deck given below:',len(n),'time(s)',sum(str(t.content).count('gives you the deck') for t in h.turns),'of', len(h.turns),'turns')
    return w,h
for seat in (1,0):
    go('turn in from the deck',seat,'sleep','come on deck','I have the deck','sleep')
    go('turn in',seat,'turn in','I have the deck','come on deck')
    go('turn in from aloft',seat,'go aloft','sleep','come on deck')
    go('from the cabin',seat,'go below','sleep','come on deck','I have the deck')
    go('from the cabin, deck taken back below',seat,'go below','I have the deck','sleep','come on deck')
    go('from the gunroom',seat,'go to the gunroom','sleep','come on deck')
    go('sleep on deck',seat,'sleep on deck','wake')
    go('the officer has it already',seat,'you have the deck','sleep','come on deck')
    go('boat',seat,'go to the boat',60,'come aboard',300)
    go('asleep, rested',seat,'sleep',30000)
    go('sleep and another order from below',seat,'sleep','set the royals','sleep')
def hurt(how):
    def f(w,h):
        from freesail.crew import health as H
        c=w.people.captain; crew=w.ship.extra['crew']; b=crew.by_id.get(c.sailor_id); print('   (wounded)',b is not None)
        if b: 
            b.hurt=how; b.dressed=False
            c.where='cockpit'
    return f
go('wounded and carried below',1,hurt('wounded'),130,'sleep','come on deck','I have the deck')
go('wounded and carried below',0,hurt('wounded'),130)
