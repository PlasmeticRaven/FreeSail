# The scripts of VERDICT-18

They read and print. `plants.py NAME` changes the throwaway copy it is run in; `sail.py` writes its log rows to a file only if `ROWS=FILE` is set. Run from the root of a tree, with Python 3.11.

- `sail.py in|out|blockade PORT DESTINATION SHIP WIND HOUR HOURS [LAT,LON]`. The must: `sail.py in ceuta gibraltar topsail-schooner 330 20 5`. Syracuse: `sail.py in syracuse palermo frigate-36 90 21 5`. In the trunk already: `sail.py in funchal porto-santo topsail-schooner 200 20 5 32.585,-16.90` and `sail.py in ustica palermo topsail-schooner 120 20 5 38.66,13.26`.
- `compare_logs.py A.json B.json`: where two saved logs differ.
- `deep_roads.py`: every port's outer road with water too deep for a cable a mile and a half off. `water_round_the_mark.py PORT...`: the deepest water inside a mile and a half, and inside two and a quarter.
- `put_to_sleep_ceuta.py`: another ship bound for Ceuta by night, put to sleep while her captain's state says "at anchor" and she is under way.
- `plants.py NAME`, then the truths 7-1117 and 7-1121.
- `water_round_every_marked_road.py`: the list of part two (slow, a few minutes).
