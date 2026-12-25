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

w,l=start(); a=w.first_hull; a.people.captain; h=officer_of(a); w.run(2); d1=page(w)
def P(w,*xs):
    for x in xs:
        try: e=d1.submit(x); Pr('  >',x,'->',e.kind,' '.join(e.text.split())[:260])
        except Exception as ex: Pr('  >',x,'EXC',ex)
P(w,'you may veer cable','go ashore'); me=caps(w)['Amazon']
for _ in range(100):
    w.run(60)
    if me.where=='shore' and not a.dealings.boat.away: break
told(); do(w,a,h,'veer cable'); w.run(1800); Pr(' ---- the page while ashore'); told(); P(w,'come aboard')
for _ in range(150):
    w.run(60)
    if me.hull and nm(w,me.hull)=='Amazon' and me.where!='boat': break
w.run(600); Pr(' ---- the page, coming home'); told(); P(w,'the anchor','the cable','ask the officer of the watch what was done','the log'); Pr('leaves',leaves(h)); n=len(a.log); w.run(1200); told()
