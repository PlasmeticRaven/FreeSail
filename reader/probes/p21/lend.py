# the two rules of the manning that the question does not ask: the guns lend hands at quarters; a spar's work gives way.  The idle hands are put to other work by this script
import sys; sys.path.insert(0,'.')
from freesail.api.session import make_world
from freesail.agents import tools
from tests.test_knowledge import _officer_seated
for ship,cond in (('merchant-brig','quarters'),('brig','quarters'),('frigate-36','quarters'),('merchant-brig','wreck'),('cutter','wreck'),('brig','wreck'),('frigate-36','wreck')):
  for order in ('set the jib','set the mainsail','set the topgallants'):
    w=make_world(7,f'data/ships/{ship}.yaml'); h=_officer_seated(w); w.run(300); w.submit('you have the deck'); r=w.ship.extra['evolutions']; crew=w.ship.extra['crew']
    if cond=='quarters': w.submit('beat to quarters'); w.run(1200)
    else:
        from tests.test_mends_126 import _carry_away
        sp=next(s for s in ('main.topgallant_mast','fore.topgallant_mast','main.topmast') if s in w.ship.spars); _carry_away(w,sp); w.run(5); w.submit('clear the wreck'); w.run(60)
    kept=0
    for s in crew.sailors:
        if s.at is None:
            if kept<1: kept+=1; continue
            if cond=='wreck' or not str(getattr(s,'quarters','') or '').startswith('gun'): s.at='elsewhere'
    at=len(w.log); a=str(tools.call(w,h.station.name,'submit_order',{'text':order})); w.run(3); L=list(w.log)[at:]
    print(ship,cond,'wreck in hand' if any(i.evo.id=='clear_wreck' for i in r.instances) else '','|',order,'|',a[-150:]); [print('       ',e.tick,e.kind,e.text[:150]) for e in [e for e in L if e.kind.startswith(('evolution.waiting','evolution.belayed','quarters.robbed','evolution.manned','evolution.started','crew'))][:4]]
