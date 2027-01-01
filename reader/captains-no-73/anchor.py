import sys; from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
from tests.test_captains_no_153 import *
from tests.test_captains_leave_153 import _seated,HIS
from freesail.orders import grammar
from freesail.orders.vocabulary import load_vocabulary
for q,t in (("may I come to an anchor, sir?","let go the anchor"),("may I come to an anchor, sir?","let go the best bower"),("may I let go the anchor, sir?","come to an anchor"),("may I come to an anchor, sir?","let go the anchor!")):
    w,h=_seated(*WHOLE); w.submit(f"ask the captain {q}",actor=HIS); w.submit("tell the officer no"); print(q,h.agent.forbidden,"|",t,grammar.parse(w.ship,t.strip("!"),load_vocabulary()).verb,"->",str(tools.call(w,OFFICER,"submit_order",{"text":t}))[:110]); w.run(600); print("    at anchor",w.at_anchor)
