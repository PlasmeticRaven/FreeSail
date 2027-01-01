# ruff: noqa
"""`Weather.locate`: the centre that new systems are drawn about, the first ship 2,000 km out, the launch followed."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
from freesail.agents import director as D
w=world_at(49.5,-5.5,climatology=True,ship_x=2000000.0); w.submit("heave to"); w.run(120); print("  aboard",[round(a) for a in w.systems._centre]); w.submit("go to the launch"); w.run(120); print("  in the launch",w.followed,[round(a) for a in w.systems._centre],"| the place the director's wind doubt asks of",round(w.ship_x_km),round(w.ship_y_km))
