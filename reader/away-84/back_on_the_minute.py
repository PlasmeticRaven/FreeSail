# ruff: noqa
"""The plainest road to it: an officer under a director's seat, standing by; the captain goes to his
launch and comes back; how many of the seconds of his return part the replay by the acts.
argv: out dir, seconds.. (he says `come alongside` at each of these seconds away)"""
import sys
from away import *  # noqa (runs no scene: argv[2:] are numbers)
from freesail.api.session import ship_factory
from freesail.core import replay
for n in map(int, sys.argv[2:]):
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        p = Play(Path(sys.argv[1]) / str(n)); p.order(f"seat: {WEIGHTS} as officer for 500 samples"); p.door(); p.run(120); p.me(*LAUNCH)
        for _ in range(n): p.d.tick(1)
        p.me("come alongside")
        while p.w.own is not p.ship:
            p.d.tick(1)
            for h in [h for _, h, _ in all_agents(p.w)]:
                if h.open_sample is not None and not h.agent.released: h.deliver(Reply(calls=(IDLE,)))
        at = p.w.clock.tick; p.run(60)
    v = replay.replay(json.loads(json.dumps(p.w.save())), ship_factory, road=replay.BY_ACTS)
    a, b = ([(e.tick, e.kind, e.text) for e in x.log] for x in (p.w, v)); k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
    print(n, "s away: aboard at", at, "on the minute" if at % 60 == 0 else "", "| by its acts:", "as played" if a == b else ("PARTS", a[k][:2], b[k][:2]), flush=True)
