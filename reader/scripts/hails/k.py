from lib import *
P=print
ck=make()
for follow in(None,"Nancy"):
  for u in("a hail","a watch"):
    w=load(ck); told_officer(w); w.run(1); dh=director(w,u); d=driver(w)
    if follow:
        P("  ",D.direct(w,f'follow "{follow}"',by="the director")[:90]); w.run(3)
        if not dh.agent.standing_by: again(w,dh,u)
        P('   now followed:',w.own.ship.name,'| the player\'s ship:',getattr(getattr(w,'players',None),'ship',None) and w.players.ship.name)
    for who,t in(('player',HAIL),('officer','tell the officer of the watch speak that brig, if you please')):
        if not dh.agent.standing_by: again(w,dh,u)
        at=w.clock.tick; e=d.submit(t); w.run(4)
        heard=[x.text[:110] for h in w.hulls.values() for x in h.log if x.tick>=at and x.kind in('hail.made','hail.answered','hail.heard') and x.actor=='sim']
        P(f'   follow={follow} stand-by {u!r} {who}: reply {e.text[:140]!r}\n      logs {heard}\n      director', [(x.get('reason')[:90],(x.get('word') or '')[:120]) for x in woke(dh,at)])
