import sys,os; sys.path.insert(0,os.getcwd())
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from tests.test_knowledge import _officer_seated, world_at, call, reply
HIS="the officer of the watch"
def seated(*lines):
    w=world_at(); h=_officer_seated(w); w.run(5)
    for l in lines: w.submit(l)
    return w,h
def leaves(h): return [x[1] for x in h.agent.leaves or ()]
