# The scripts of VERDICT-17

They read and print (`names.py OUTFILE` writes its list where you say; `plants.py NAME` changes the throwaway copy it is run in). Run from the root of a tree, with Python 3.11.

- `sail.py in|out|blockade PORT DESTINATION SHIP WIND HOUR HOURS [LAT,LON]`; `sail_all_said.py` the same, with every order and course. The must: `sail.py in gibraltar ceuta frigate-36 200 20 8`, `sail.py in tarifa ceuta frigate-36 200 21 8`; the check that it is new: `sail.py in gibraltar ceuta frigate-36 200 21 3 36.085,-5.378`.
- `roads.py [PORT...]`: the sixteen marks, their water and their neighbours. `moorings.py`: La Rochelle, Lorient, and the water about St Malo's road. `names.py`: every name the chart answers to, and the counts of 7-1117.
- `put_to_sleep.py`: another ship bound for Gibraltar by night, put to sleep while her captain's state says "at anchor" and she is under way.
