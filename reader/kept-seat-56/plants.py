# ruff: noqa
"""Each fault planted in turn in a copy, tests/test_session_kept.py run on it: red or not."""
import subprocess, sys, os
from pathlib import Path
R = Path.cwd(); PY = sys.executable
H='freesail/agents/harness.py'
P = [
 ("another model has the leaves of the one before", H, '        if not as_it_held:\n            a.end_leave()\n            a.general, a.general_words = False, ""\n', ''),
 ("the deck given elsewhere stays held over", H, '            if other.agent.deck_held_over:  #', '            if False:  #'),
 ("a telling gives an empty station leave", 'freesail/world/reports.py', '    _keep(agent, [*(x for x in _kept(agent) if x not in new), *again])\n', ''),
 ("consent asked afresh, and all had again", 'freesail/agents/remote.py', 'self._take_station(seat, rec, afresh=True)', 'self._take_station(seat, rec)'),
 ("the acts end what is held over", 'freesail/core/acts.py', 'or "agent.held_over" in encoded:', 'or False:'),
 ("the harbour's end is the owner's Stop", 'freesail/ui/harbour.py', '            self._sessions_close()\n            for door in list(self.doors.values()):\n                # (and one whose session has ended and whose station is kept: package 152)\n                if door.running or self._keeps_for(door):\n                    with contextlib.suppress(Exception):\n                        self.stop_door(door.id)\n            with self.driver.lock:', '            for door in list(self.doors.values()):\n                if door.running:\n                    with contextlib.suppress(Exception):\n                        self.stop_door(door.id)\n            with self.driver.lock:'),
 ("the player's seat leaves it held over", 'freesail/agents/seat.py', 'held.agent.end_held_over()', 'pass'),
 ("the empty station's standing down leaves the leaves", H, '            a.end_held_over()\n            a.had_deck', '            a.held_over = None\n            a.had_deck'),
]
for name, f, a, b in P:
    subprocess.run(["git", "checkout", "-q", "-f", "HEAD"]); p = R / f; s = p.read_text()
    if s.count(a) != 1: print("NOT PLANTED", name, s.count(a), flush=True); continue
    p.write_text(s.replace(a, b))
    r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--slow", "-n2", "tests/test_session_kept.py"], capture_output=True, text=True, timeout=900, env=os.environ | {"PYTHONPATH": str(R)})
    bad = [l for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("red " if bad else "GREEN", name, "|", (bad or r.stdout.splitlines()[-1:])[0][:170], flush=True)
subprocess.run(["git", "checkout", "-q", "-f", "HEAD"])
