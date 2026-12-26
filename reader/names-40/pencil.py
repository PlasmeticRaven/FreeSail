# ruff: noqa
"""One save the player named, opened twice with the clock stopped: in the first game the player pencils the chart, and a station is stood down; in the second the station is stood down. Is the pencil kept? python pencil.py"""
from names import *
d=Path(tempfile.mkdtemp()); s=d/"mine.json"; replay.save_to_file(game("fill away"),s); own=d/"saves"; own.mkdir()
a,_=replay.load_report(s,ship_factory); mark(a,"kelp here"); p=leaves(a,own); print("first:",p.name,marks(replay.load_report(p,ship_factory)[0]))
b,_=replay.load_report(s,ship_factory); q=leaves(b,own); print("second:",q.name); 
for f in sorted(own.glob("*.json")): print("  ",f.name,"opens with",marks(replay.load_report(f,ship_factory)[0]))
