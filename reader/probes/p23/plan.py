# what is no input in my scenes (a brig struck, a ship done with), made at the same second in play and in every replay
import os
from freesail.core.world import World
from freesail.combat import action
PLAN={k:int(v) for k,v in (x.split('=') for x in os.environ.get('PLAN','').split(',') if x)}
_whole=World._second
def _second(self):
    _whole(self)
    if not self.is_followed: return
    v=self.vessels.find('X')
    if v is None: return
    if self.clock.tick==PLAN.get('strike') and not v.struck: action.strike(v.crew,False,'to the frigate')
    if self.clock.tick==PLAN.get('done'): v.done=True
World._second=_second
