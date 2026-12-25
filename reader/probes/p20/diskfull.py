# a save that fails: at the second's end, between two, and at a leaving: what the player is told
import sys,pathlib,io; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.core.world import World
from freesail.ui.console import Console
from freesail.agents.fake import Fake,call
from freesail.agents import Reply
from freesail.agents.remote import _save_in
from tests.test_clock_fault import frigate_world,_held
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True)
def full(*a,**k): raise OSError(28,'No space left on device')
real=replay._saved; replay._saved=full
w=frigate_world(); out=io.StringIO(); c=Console(w,out=out)
for line in (f'save {D}/a.json',):
    try: c.handle_line(line)
    except Exception as e: print('RAISED',type(e).__name__,e)
print('console says:',out.getvalue()[-500:])
said=[]; h=_held(w,'second officer',30); h.save_fn=lambda g,why: _save_in(D,said.append,g,why); w.run(29); h.model=Fake([Reply(calls=(call('opt_out',reason='Enough.',final=True),))],loop=True)
print('--- a model leaves by its own reply, inside the second:'); sys.stdout.flush(); w.run(1); sys.stderr.flush(); print('released',h.agent.released,'said',said,'fault',w.fault)
