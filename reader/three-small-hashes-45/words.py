# ruff: noqa
"""What the captain's channel makes of longer words, trunk beside hash. python words.py (cwd a tree)"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tools"))
from checkpoint_names import scenario_world
from freesail.orders import _whose_order
W=["captain: stand aside","Captain, stand aside.","captain: stand aside!","captain:stand aside","captain  :  stand aside","captain: please stand aside","captain: stand aside and steer north","captain: stand aside until noon","stand aside","Mr Bowen: stand aside","mr bowen, stand aside","captain: tell the lieutenant to stand aside","ship \"X\": stand aside","ship \"X\": carry on","captain: carry on.","captain: do not carry on",'standing order "a": at noon then captain: stand aside','standing order "b": at noon then captain: carry on',"captain: steer north","mate: stand aside","the enemy","the captain"]
for t in W:
    w=scenario_world(R/"data/scenarios/first-action.yaml",30); e=w.submit(t); print(f"{t[:52]:54}|{_whose_order(w.ship,t)}|{e.kind}|{e.text[:120]}|aside {w.captain.aside}",flush=True)
