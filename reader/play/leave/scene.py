"""The Amazon at sea by night with Mr Pearce's station, the officer of the watch's, held by the repository's own stand-in; his words are typed for him. Orders, prints. Run from a worktree's top; K2 is ../lights."""
import sys,os; K_=os.path.join(sys.argv[1],'..','lights'); exec(open(K_+'/scene.py').read())
from freesail.agents import Harness, SamplingPolicy, reply; from freesail.agents.fake import Fake; from freesail.agents import agent as AG, tools
HIS='the officer of the watch'; OFF=AG.OFFICER
def seat(w,rules=None): h=Harness(w,AG.officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),10**6,world=w),Fake([reply('')],loop=True)); h.start(); w.run(5); return h
def sea(ships=(),start='1805-06-12T20:30',seated=True,**k):
    w=world(list(ships),start=start,**k); h=seat(w) if seated else None; w.__dict__['_n']=len(list(w.log)); hear(w); return w,h
def hear(w):
    """what is told to the player alone, as the console shows it"""
    if '_heard' not in w.__dict__: w.__dict__['_heard']=[]; w.needs.listeners.append(lambda e: w.__dict__['_heard'].append(e.text))
    for x in w.__dict__['_heard']: print('        * TOLD HIM:',x[:260])
    w.__dict__['_heard'].clear()
def news(w,all=False,kinds=('agent.','person.','needs','captain','lookout.sighting','order.rejected','company','deck','sleep','free')):
    hear(w); L=list(w.log); n=w.__dict__['_n']; w.__dict__['_n']=len(L)
    for e in L[n:]:
        if all or e.kind.startswith(kinds): print(f'        . {e.kind}: {e.text[:330]}')
def st(w,h): 
    c=w.people.captain; d=h.agent if h else None
    return f"[captain {c.where}{', asleep' if getattr(getattr(c,'needs',None),'asleep',False) else ''}; officer {'HAS the deck' if d is not None and d.has_deck else 'no deck'}{', general' if d is not None and d.general else ''}{', leaves '+str([x[1] for x in d.leaves]) if d is not None and d.leaves else ''}]"
def cap(w,h,o): e=w.submit(o); print(f'  {w.clock.ship_time:%H:%M} CAPTAIN > {o}\n      -> {e.kind} | {e.text[:420]}'); news(w); print('     ',st(w,h)); return e
def off(w,h,o): 
    e=w.submit(o,actor=HIS); print(f'  {w.clock.ship_time:%H:%M} OFFICER > {o}\n      -> {e.kind} | {e.text[:330]}'); news(w); return e
def go(w,h,s): w.run(s); print(f'  ... {s//60} min'); news(w); print('     ',st(w,h))
def notices(h,clear=True):
    for n in h.agent.notices: print('      (told to Mr Pearce:',n[:300],')')
    if clear: h.agent.notices.clear()
from freesail.agents import call
def his_order(h,o):
    """the officer's order by his own tool, as a seated model gives it; (did it go, what he was told)"""
    w=h.world; n=len(list(w.log)); r=h._call(call('submit_order',text=o)); t=getattr(r,'text',None) or getattr(r,'result',None) or str(r)
    return any(e.kind in('order.accepted','evolution.started','signal.ordered','helm.order') for e in list(w.log)[n:]),t
def order(w,h,o): ok,t=his_order(h,o); print(f'  {w.clock.ship_time:%H:%M} OFFICER orders > {o}\n      -> {"GOES" if ok else "REFUSED"} | {t[:260]}'); news(w); print('     ',st(w,h))
