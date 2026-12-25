from lib import *
P=print
LARK='ship: a cutter "Lark" of Britain at 49 30.4 N 5 30 W, bound for Falmouth'
ck=make(); ck2=make("crewed",(LARK,)); far=make("far")
stage=hasattr(D,'hail_passed')
def logs(w,n,pre='   '):
    for e in list(w.log)[n:]:
        if e.kind.split('.')[0] in('hail','standing','sail','order','agent') or 'hail' in e.text: P(pre,e.kind,'['+e.actor+']',e.text[:210])
P('== 4. Nancy held by a model; director on a watch / a hail; and by an officer only')
def nancy(act,st=captain):
    return lambda w: seat(K.station_world(w,"Nancy")[1],st,act)
for name,st in(('captain',captain),('officer',officer)):
  for u in("a watch","a hail"):
    w=load(ck)
    done=[]; done0=[]
    def act(last,_t):
        s=str(last.get('reason') or '')+str(last.get('heard') or '')
        if 'hails us' in s and not done:
            done.append(1)
        elif not done0: done0.append(1); return sb('a watch')
        else: return Reply()
        if True: return reply("",call("submit_order",text="say to her: the Nancy, by her own model"),call("stand_by",until="a watch"))
        return sb("a watch")
    h=nancy(act,st)(w); w.run(3); dh=director(w,u); at=w.clock.tick; n=len(w.log)
    e=w.submit(HAIL); w.run(8)
    P(f' model at the {name}, director by {u!r}: reply:',e.text[:230]); logs(w,n)
    P('   model woken',[x.get('reason')[:120] for x in woke(h,at)],'\n   director',[(x.get('reason'),(x.get('word') or '')[:200],[y['text'][:80] for y in x.get('log') or [] if 'hail' in y['kind']]) for x in woke(dh,at)])
P("== 4b. the rules captain's, no director seated"); 
for c in(ck,far):
    w=load(c); n=len(w.log); e=w.submit(HAIL); w.run(5); P('  ',e.text[:250])
P('== 5. standing orders')
def so(w,x):
    e=w.submit(x); P('   >',x,'=>',e.kind,e.text[:200])
w=load(ck2); so(w,'standing order "speak up": at a hail then beat to quarters'); so(w,'standing order "hailed too": at hailed then take in the mizzen topsail')
n=len(w.log); w.submit(HAIL); w.run(5); P(' own hail:'); logs(w,n)
n=len(w.log); e=w.world_order('ship "Nancy": order hail the Lark: what ship is that?'); w.run(5); P(' the Nancy hails the Lark, both within hail of us:',e.data.get('result')); logs(w,n)
A=K.station_world(w,"Nancy")[1]; n=len(w.log); e=A.submit("hail the frigate: what ship is that?",actor="the captain"); w.run(5); P(' the Nancy hails us:',e.text[:120]); logs(w,n)
P('== 5b the officer hails, a standing order of the ship; and one IN the standing order that hails')
w=load(ck2); told_officer(w); w.run(2); so(w,'standing order "speak up": at a hail then hail the brig: we heard you'); n=len(w.log); w.submit("tell the officer of the watch speak that brig, if you please"); w.run(5); logs(w,n)
n=len(w.log); A=K.station_world(w,"Nancy")[1]; A.submit("hail the frigate: what ship is that?",actor="the captain"); w.run(20); P(' hailed:'); logs(w,n)
P('== the standing order at `a hail answered` still by our own hail?')
w=load(ck); so(w,'standing order "ans": at a hail answered then beat to quarters'); n=len(w.log); w.submit(HAIL); w.run(5); logs(w,n)
