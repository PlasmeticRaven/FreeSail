# the officer's leave with the captain away in the boat. mode: sea | port
import os,sys; mode=sys.argv[1]; src=open(os.environ['S']+'/h/v.py').read(); src=src[:src.index("DOOR=[")]; exec(src)
from freesail.agents import Reply
Pr=print
def officer_of(hull):
    def act(last,_t):
        wd=str(last.get('word') or '') if isinstance(last,dict) else ''
        for x in LINES:
            if f'DO {x}' in wd: return reply("",call("submit_order",text=x),call("stand_by",until="eight bells"))
        return Reply()
    h=Harness(hull,OFF(SamplingPolicy.in_lockstep(100000,'urgent','urgent'),world=hull),Fake([act],loop=True),save=lambda a,b:None); h.model_name,h.door='fake','runner'; h.start(); return h
LINES=['heave to','fill away','wear ship','tack ship','set the royals','veer cable','weigh','make the signal to weigh','make sail','come to an anchor']
def show(w,a,n,pre='     '):
    for e in list(a.log)[n:]:
        if e.kind.split('.')[0] in('order','agent','leave','captain','person','report','station','evolution','wind','weather') and e.kind not in('agent.resumed','agent.stood_by','evolution.progress'): Pr(pre,w.clock.ship_time.strftime('%H:%M'),str(e.ship_time)[11:16],e.kind,f'[{e.actor}]',' '.join(e.text.split())[:230])
def do(w,a,h,x):
    n=len(a.log); h.add_word('DO '+x,'the harness'); w.run(4); Pr('  OFFICER tries',x); show(w,a,n)
SEEN=[]
def page(w):
    d=Driver(w,compression=60.0); d.hold(); d.add_listener(lambda m: SEEN.append(m['event']) if m.get('type')=='event' else None); return d
def told():
    for e in SEEN: Pr('       PLAYER READS',str(e.get('ship_time',''))[11:16],e.get('kind'),' '.join(str(e.get('text')).split())[:220])
    SEEN.clear()
def leaves(h): return [str(getattr(x,'text',x))[:80] for x in (getattr(h.agent,'leaves',None) or [])]
if mode=='sea':
    w=hove_to_world()
    for x in('ship: a frigate "Lynx" of Britain at 49 30.4 N 5 30 W, bound for Falmouth, intent: bound for Falmouth','ship "Lynx": order heave to for a watch'): Pr(T(w.world_order(x),100))
    w.run(125); a=w.first_hull; a.people.captain; l=by(w)['Lynx']; h=officer_of(a); w.run(2)
    n=len(a.log); page(w); P(w,'you may fill away','you may not tack ship'); w.run(30); show(w,a,n); Pr('  leaves',leaves(h),'deck',h.agent.has_deck)
    for x in('tack ship','set the royals'): do(w,a,h,x)
    told(); P(w,'send the boat to the frigate with the captain')
    me=caps(w)['Amazon']
    for _ in range(80):
        w.run(30)
        if me.where=='boat' and not M._in_the_boat_at_the_side(w,me): break
    wh(w); Pr('  leaves in the boat',leaves(h)); P(w,'you may tack ship','belay that','you may heave to')
    for _ in range(60):
        w.run(60)
        if me.where!='boat': break
    wh(w); Pr('  leaves with the captain in the Lynx',leaves(h)); P(w,'you may tack ship','tell the officer of the watch to fill away')
    Pr(T(w.world_order('weather: low "the low" radius 300 km at 1805-06-10T10:30 0 0 985'),160)); w.run(900); P(w,'the wind'); Pr('  ---- what the page showed while away'); told()
    for x in('fill away',): do(w,a,h,x)
    w.run(60); do(w,a,h,'heave to'); w.run(300); Pr('  ---- the page'); told(); n=len(a.log); P(w,'come aboard')
    for _ in range(120):
        w.run(60)
        if me.hull and nm(w,me.hull)=='Amazon' and me.where!='boat': break
    Pr('  ---- the page, to coming aboard'); told(); wh(w); w.run(300); show(w,a,n); told(); Pr('  leaves on return',leaves(h)); P(w,'the reports','report','ask the officer of the watch what was done','read the log','what may the officer do','who has the deck'); 
    for x in('fill away','heave to','tack ship'): do(w,a,h,x)
    P(w,'belay that','you may not heave to'); Pr('  leaves',leaves(h)); do(w,a,h,'heave to')
else:
    w,l=start(); a=w.first_hull; a.people.captain; h=officer_of(a); w.run(2); page(w)
    n=len(a.log); P(w,'you may veer cable','you may weigh if the wind comes north'); show(w,a,n); Pr('  leaves',leaves(h)); P(w,'go ashore'); me=caps(w)['Amazon']
    for _ in range(100):
        w.run(60)
        if me.where=='shore': break
    wh(w); P(w,'you may weigh','you may not veer cable','belay that'); Pr('  leaves ashore',leaves(h)); Pr(T(w.world_order('weather: low "the low" radius 300 km at 1805-06-10T10:50 0 0 985'),160)); w.run(900); Pr('  ---- the page'); told()
    for x in('veer cable',): do(w,a,h,x)
    n=len(a.log); w.run(3000); Pr('  ---- the page'); told(); P(w,'come aboard')
    for _ in range(120):
        w.run(60)
        if me.hull and nm(w,me.hull)=='Amazon' and me.where!='boat': break
    Pr('  ---- the page, to coming aboard'); told(); wh(w); w.run(300); show(w,a,n); told(); Pr('  leaves on return',leaves(h)); do(w,a,h,'veer cable'); do(w,a,h,'weigh'); P(w,'you may not veer cable'); do(w,a,h,'veer cable')
