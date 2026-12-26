"""V42, added: let go aboard us and seated again at home BY THIS BUILD'S ROAD; saved, loaded: her marks, and what the load says. From a tree's root."""
import sys, tempfile
from pathlib import Path
sys.path[:0]=["tests","."]
from tests import test_captain_away_at_load as T
from freesail.agents import Reply
from freesail.agents.fake import Fake
from freesail.world import movement
w,x,h=T._away(); h.door_act("stand_down","to rest","its own word"); movement.put_aboard(w,x.people.captain,x); movement.station_with_its_person(h)
h.reseat(Fake([Reply()],loop=True),identity="another",door="runner"); h.save_fn=lambda *_:None
print("marks", T._marks(x), "deck", h.agent.deck, "at home", not h.visiting)
_g,hers,words=T._opened(w,Path(tempfile.mkdtemp())/"g.json"); print("loaded", T._marks(hers), "said", words)
