import sys; sys.path[:0]=[".","tests"]
import time,tempfile,pathlib,os,threading
import tests.test_ship_gl as G
from freesail.agents import mcp_server as M
from freesail.agents.remote import GameClient
gg=G.held_game(pathlib.Path(tempfile.mkdtemp())); g=next(gg); d=g.driver
import inspect
for n in ("GameClient",): print(inspect.signature(GameClient.__init__))
print([k for k in dir(g.world.agents) if not k.startswith("_")][:20]); print(inspect.signature(M.Bridge.__init__))
os._exit(0)
