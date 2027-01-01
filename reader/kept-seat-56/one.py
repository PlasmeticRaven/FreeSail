# ruff: noqa
import words,others,tempfile
from pathlib import Path
import test_session_kept as K
w=K.Watch(Path(tempfile.mkdtemp())); v,world=words.reopen(w)
for o in ("you may not work the ship","tell the officer: shorten sail"): print(world.submit(o).text[-120:])
h=K._again(world); print(others.st(h),[e.text[-120:] for e in world.log if "takes the station again" in e.text][-1])
