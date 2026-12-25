# where the mark lives; belayed, the station let go, another seated; in a save, in a checkpoint; how many lines and wakes
import sys,json,pickle,pathlib; sys.path.insert(0,'.')
from freesail.api.session import make_world,ship_factory
from freesail.agents import tools
from freesail.agents.fake import Fake,call,reply
from freesail.agents.model import Reply
from freesail.core import replay
from tests.test_knowledge import _officer_seated
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True); which=sys.argv[2:]
def order(t): return call('submit_order',text=t)
def base(orders=('sound the well','set the mainsail','set the topgallants','brace the yards square')):
    w=make_world(7,'data/ships/cutter.yaml'); w.run(300); stand=reply('',call('stand_by',until='eight bells'))
    h=_officer_seated(w,[stand,reply('',*[order(o) for o in orders[:2]]),reply('',*[order(o) for o in orders[2:]]),stand],loop=False); w.submit('you have the deck'); w.run(60); return w,h
def marks(w): return [(i.evo.id,i.subject_id,i.params.get('told_few'),i.given) for i in w.ship.extra['evolutions'].instances]
def show(w,t): return [(e.tick,e.kind,e.text[:130],(e.data or {}).get('station','')) for e in w.log if e.tick>=t and (e.kind=='evolution.manned' or e.kind=='agent.resumed')]
if 'plain' in which:
    w,h=base(); print('marks',marks(w)); s=json.dumps(w.save()); print('mark in the save json:','told_few' in s); w.run(1500); print('lines',show(w,360),'marks left',marks(w))
if 'belay' in which:
    w,h=base(); t=w.clock.tick; print('marks',marks(w)); print(w.submit('belay that').text[:120]); print('after belay',marks(w)); w.run(1200); print(show(w,t))
if 'relief' in which:
    w,h=base(); t=w.clock.tick; h.door_act('stand_down','the driver stopped','the door'); print('let go; marks',marks(w)); 
    h.reseat(Fake([reply('',call('stand_by',until='eight bells'))],loop=True),identity='another model',door='runner'); w.run(600); print('another model seated, gave no order:'); [print('   ',x) for x in show(w,t)]
if 'gone' in which:
    w,h=base(); t=w.clock.tick; h.door_act('stand_down','the driver stopped','the door'); w.run(600); print('nobody seated:',show(w,t))
if 'seat' in which:
    # the player at a lieutenant's seat
    from freesail.agents.seat import PlayerSeat
    import inspect; print(inspect.signature(PlayerSeat.__init__))
