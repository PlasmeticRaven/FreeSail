from lib import *
from lib import _officer_seated
from datetime import datetime
from freesail.world.needs import needs_of
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import destination
from freesail.core import replay as R
from freesail.api.session import ship_factory
from pathlib import Path
import math
seat=sys.argv[1]; mode=sys.argv[2]; f=Path(os.environ['S']+f'/lv2/night.{seat}.{sys.argv[3]}.json')
def st(w,t):
    h=(w.agents or {}).get(OFFICER); c=w.people.captain; s=w.ship
    print(f'  == {t}: tick {w.clock.tick} deck {"officer" if h and h.agent.deck else "-"} captain {c.where} {"asleep" if needs_of(c).asleep else "awake"} heading {math.degrees(s.heading):.0f}; leaves {leaves(h) if h else ""}; kept orders {len(getattr(s,"standing",[]) or [])}; sail {w.readings["strangers"]["count"] if isinstance(w.readings["strangers"],dict) and "count" in w.readings["strangers"] else len(w.readings["strangers"]["items"])}')
def first_wake(w,n):
    c=w.people.captain
    for _ in range(n):
        if not needs_of(c).asleep: print('   woke at',w.clock.tick,[e.text[:150] for e in list(w.log)[-4:]]); return
        w.run(1)
def give(w,*os_):
    for o in os_:
        a=None
        if isinstance(o,tuple): a,o=o
        e=w.submit(o,actor=a) if a else w.submit(o); print('    ',(a or 'captain')[:22],'|',o,'->',e.text[:260]); w.run(2)
def rest(w):
    
    first_wake(w,130); st(w,'a sail near'); give(w,(HIS,'set the topgallants'),(HIS,'call the captain: a sail on the starboard bow')); w.run(70); st(w,'called'); said=[e.text for e in w.log if e.kind.startswith(('need','captain','person','report'))][-5:]; print('      said:',said); give(w,'come on deck','I have the deck','the standing orders',(HIS,'set the royals')) ; w.run(120); st(w,'on deck'); give(w,'sleep'); w.run(600); st(w,'two minutes asleep, turned in again')
if mode=='make':
    w=world_at(start=datetime(1805,6,10,19,50)); h=_officer_seated(w) if seat=='seated' else None; w.run(5)
    r=w.world_order('ship: a brig-sloop "Espion" of France at '+os.environ.get('AT','49 47 N 5 36 W')+', bound for Falmouth, intent: bound for Falmouth','the director'); print('  ',r.text[:200])
    w.run(70); give(w,'steer north west','keep the wind two points abaft the beam' if 0 else 'if the wind shifts two points, call the captain','you may take in the topgallants','tell the officer call me if a sail is seen','heave the log every hour','take in the topgallants')
    w.needs.take_in_hand(w.people.captain); needs_of(w.people.captain).awake_h=17; st(w,'at the turning in')
    give(w,'sleep'); first_wake(w,600); st(w,'asleep'); R.save_to_file(w,f); print('  saved'); rest(w)
    for e in w.log:
        if e.tick>190 and ('captain' in e.text.lower() or 'deck' in e.text.lower() or 'reef' in e.text.lower() or 'Aloft' in e.text) and 'stands by until' not in e.text: print('     log',e.tick,e.text[:200])
else:
    for how in('checkpoint','journal','replay'):
        d=R.load_file(f); cp=R.checkpoint_path(f); off=Path(str(cp)+'.off')
        try:
            if how!='checkpoint': cp.rename(off)
            g,rep=R.load_report(f,ship_factory,replay_anyway=True,**({'road':how} if False else {})); print('####',how,'->',rep.how,'|',' / '.join(rep.words)[:400]); st(g,'opened'); rest(g); print('   digest',g.log.digest()[:12])
        except Exception as x: print('####',how,type(x).__name__,str(x)[:300])
        finally:
            if off.exists(): off.rename(cp)
