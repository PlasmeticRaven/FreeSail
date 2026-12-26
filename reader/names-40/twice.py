# ruff: noqa
"""The save asked for twice: is asking free of any mark on the game? And the first lines of a log digested as a save has them. python twice.py"""
from names import *
w=game(consort="heave the lead"); a=json.dumps(w.save(),sort_keys=True); b=json.dumps(w.save(),sort_keys=True); print("asked twice, one and the same:",a==b)
l=w.first_hull.log; print("whole digest unchanged by the new argument:",l.digest()==l.digest(None)==l.digest(len(l)),"nought lines:",l.digest(0)[:8])
