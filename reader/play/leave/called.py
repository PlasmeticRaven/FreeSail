"""The captain a day on deck, turned in and asleep, and called by every road: his officer's word, a word to him, an urgent line, his own orders, or rested of himself; the deck given by word, by his going below, taken back, or nobody seated. called.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
base=world([],start='1805-06-12T08:00'); print(base.submit('how am I').text[:200]); base.submit('heave to'); base.run(int(13.5*3600)); print(base.submit('how am I').text[:200],base.clock.ship_time)
def asleep(first,seated):
    w=replay.trial_copy(base,raising=True); h=seat(w) if seated else None; w.__dict__['_n']=len(list(w.log)); hear(w)
    for o in first: cap(w,h,o)
    if h: h.agent.notices.clear()
    w.run(1200); news(w); print('     ',st(w,h)); return w,h
import io,contextlib
def quiet(f,*a):
    b=io.StringIO()
    with contextlib.redirect_stdout(b): r=f(*a)
    return r,b.getvalue()
CASES=(('turned in from the deck',('turn in',),True),('the deck given by word, then turned in',('Mr Pearce, you have the deck','turn in'),True),('gone below, the deck taken back, then turned in',('go below','I have the deck','turn in'),True),('nobody seated',('turn in',),False))
ROADS=((HIS,'send for the captain: a sail on the larboard bow'),(HIS,'call the captain: she is standing into danger'),(HIS,'say to the captain A sail on the larboard bow, sir'),('captain','come on deck'),('captain','who has the deck'),('captain','tack ship'),('captain','I have the deck'),('world','aboard: a seam found working'))
for tag,first,seated in CASES:
    (_,t)=quiet(asleep,first,seated); print('\n########',tag); print(t)
    for who,o in ROADS:
        if who==HIS and not seated: continue
        (w,h),_=quiet(asleep,first,seated); print('\n  -- asleep:')
        if who=='world': e=w.world_order(o,source=knowledge.OWNER_SOURCE); print('   world:',e.text[:160]); news(w); print('     ',st(w,h))
        else: (off if who==HIS else cap)(w,h,o)
        go(w,h,120)
        if who!='captain': cap(w,h,'I have the deck'); cap(w,h,'turn in'); go(w,h,600); (off(w,h,'say to the captain The sail has gone about, sir') if seated else None); go(w,h,60)
    (w,h),_=quiet(asleep,first,seated); print('\n  -- nobody calls him')
    for k in range(10):
        w.run(3600); news(w)
        if not w.people.captain.needs.asleep: break
    print('   woke by',w.clock.ship_time,st(w,h)); cap(w,h,'come on deck'); cap(w,h,'I have the deck')
