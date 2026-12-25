from lib import *
w=load(make()); told_officer(w); w.run(1); dh=director(w,"a hail"); d=driver(w)
for t in(HAIL,"tell the officer of the watch speak that brig, if you please"):
    n=len(w.log); at=w.clock.tick; print('>>',clock(w),t,'=>',str(getattr(d.submit(t),'text',''))[:300]); w.run(3)
    for e in list(w.log)[n:]: print('   log',e.kind,e.actor,e.text[:230])
    for x in woke(dh,at): print('   DIRECTOR',json.dumps({k:x.get(k) for k in('reason','word','heard','events','log','new') if x.get(k)},default=str)[:2500])
    if dh.agent.standing_by is False or not dh.agent.standing_by: again(w,dh,"a hail")
