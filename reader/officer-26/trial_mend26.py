# ruff: noqa
"""The reader's trial mend for the replay of an older save: python trial_mend26.py <copy>."""
import sys
p=sys.argv[1]+"/freesail/core/acts.py"; s=open(p).read()
old='''            data=decode(d.get("data") or {}),
        )
        return
'''
assert s.count(old)==1
new='''            data=decode(d.get("data") or {}),
        )
        _the_captains_answer(world, d["kind"], str(d["text"]), decode(d.get("data") or {}))
        return
'''
s=s.replace(old,new)+'''

def _the_captains_answer(world: Any, kind: str, said: str, data: dict[str, Any]) -> None:
    """A model captain's answer to a station, of a build that kept no leave by it: heard now. A build
    that did has what stood in its own acts."""
    from freesail.agents.harness import holder_of
    from freesail.world import reports

    if kind != "agent.said" or data.get("station") != "captain" or not data.get("question"):
        return
    h = holder_of(world, str(data.get("to") or ""))
    if h is None or "agent.leaves" in (getattr(h, "_journaled", None) or {}):
        return
    reports.keep_captains_word(world.ship, h.agent, said.removeprefix("[captain] "))
'''
open(p,"w").write(s)
