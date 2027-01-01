# ruff: noqa
"""A SEATED director gives the order twice by its own tool, in one reply and in two; and the replay of it."""
import sys,json
from pathlib import Path
import pytest
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_directors_last_word import *  # noqa
@pytest.mark.parametrize("how",["in one reply","in the next reply"])
def test_it(tmp_path,how):
    u=Under(tmp_path); w=u.g.world; a=call("world_order",text=ORDER)
    script=[reply("",a,a),Reply()] if how=="in one reply" else [reply("",a),reply("",a),Reply()]
    d=seat_director(w,Fake(script,loop=False,when_done=Reply()))
    for _ in range(6):
        if u.desk._stand_downs or u.h.agent.released: break
        u.g.driver.tick(EVERY)
    print("\n==",how,": released before it was told",u.h.agent.released,"| waiting",len(u.desk._stand_downs),"|",u.h.agent.released_reason); r=str([t.content for t in d.turns]); print("   the director was told: held",D.LAST_WORD_FIRST_WORDS in r,"; done",r.count("given up ("))
    u.b.wait=2.0; print("   the station's call:",u.held()[:140])
