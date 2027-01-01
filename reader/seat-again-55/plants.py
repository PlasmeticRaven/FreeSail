# ruff: noqa
"""Each fault planted in turn in a copy, the two test files of `seat again:` run on it: red or not."""
import subprocess, sys, os
from pathlib import Path
R = Path.cwd(); PY = sys.executable
S='freesail/world/seats.py'; H='freesail/ui/harbour.py'; DI='freesail/agents/director.py'; RP='freesail/core/replay.py'; RM='freesail/agents/remote.py'
P = [
 ("consent not read", S, '    _yes_or_refuse(world, model, door, played)\n    seats = _seats(world)\n', '    seats = _seats(world)\n'),
 ("grant not asked", S, '    grant = _grant_naming(world, model)\n    _yes_or_refuse(world, model, door, played)\n    seats', '    grant = (getattr(world.scenario, "director", None) or {})\n    _yes_or_refuse(world, model, door, played)\n    seats'),
 ("any leaving kept", S, 'return bool(last) and last[0].by in {by for _program, by in DOORS.values()}', 'return bool(last)'),
 ("another model's drop kept", S, '    if h is None or h.model_name != seat.get("model"):\n        return False\n    last', '    if h is None:\n        return False\n    last'),
 ("number not fresh", S, '    number = _fresh_number(world)\n    if held:', '    number = int(seat.get("number") or 1)\n    if held:'),
 ("spent not refused", S, '        if used >= budget:', '        if False:'),
 ("seats at once not asked", S, '        _at_once_or_refuse(world, grant)\n        if target is None:', '        if target is None:'),
 ("free station not asked", S, '        _on_hers_or_refuse(grant, target)\n        _free_or_refuse(world, target)\n        if target.get("person"):\n            _bind_voice(world, target)\n        seat = {k', '        _on_hers_or_refuse(grant, target)\n        if target.get("person"):\n            _bind_voice(world, target)\n        seat = {k'),
 ("used not counted on", S, 'seat["samples_at"] = now - used', 'seat["samples_at"] = now'),
 ("hours not counted on", S, 'seat["admitted"] = int(world.clock.tick) - used', 'seat["admitted"] = int(world.clock.tick)'),
 ("a seat of the voyage counted", S, '    w.director_seats_again = int(', '    w.director_seats_made += 1\n    w.director_seats_again = int('),
 ("the book kept after the order", S, '        ended_seats(world).pop(key, None)\n        said', '        said'),
 ("a running session not refused", DI, 'if not refused and held and running is not None and running(key):', 'if False:'),
 ("the switch not asked", DI, '        refused = asked() if asked is not None else "this harbour starts no seat at that door"\n        running', '        refused = None\n        running'),
 ("no input written", S, '            inputs.append({"tick": world.clock.tick, "seat_again": entry})', '            pass'),
 ("the kind missing", RP, '        "seat_again",\n', ''),
 ("the desk's words as at first", RM, '        if held.get("admitted") is not None:\n            # taken', '        if False:\n            # taken'),
 ("admitted anew at a taking", S, '    if seat.get("admitted") is not None:\n        return seat, True\n', ''),
 ("the harbour starts it itself at a reload", H, 'if self._tell_director(world, words):\n                            self.seat_doors[key] = None, number\n                        continue', 'self._tell_director(world, words)'),
]
only = sys.argv[1:] 
for name, f, a, b in P:
    if only and name not in only: continue
    subprocess.run(["git", "checkout", "-q", "-f", "HEAD"]); p = R / f; s = p.read_text()
    if s.count(a) != 1: print("NOT PLANTED", name, s.count(a), flush=True); continue
    p.write_text(s.replace(a, b))
    try:
        r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--slow", "-n2", "tests/test_seat_again.py", "tests/test_seat_taken_again.py"], capture_output=True, text=True, timeout=240, env=os.environ | {"PYTHONPATH": str(R)})
        bad = [l for l in r.stdout.splitlines() if l.startswith("FAILED")]
        print("red " if bad else "GREEN", name, "|", (bad or r.stdout.splitlines()[-1:])[0][:150], flush=True)
    except subprocess.TimeoutExpired: print("red? (hung)", name, flush=True)
subprocess.run(["git", "checkout", "-q", "-f", "HEAD"])
