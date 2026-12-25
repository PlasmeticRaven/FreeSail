# The scripts of VERDICT-15

They read and print; `plants.py` changes the throwaway copy it is run in. Run each from the root of a tree, with Python 3.11.

- `captain.py SHIP HOUR WIND KNOTS SEED HOURS`: a captain for St Malo from off Cape Frehel; distances are from the anchorage, whatever tree it is run in.
- `close.py SHIP HOUR WIND KNOTS SEED FROM TO`: the same, every half minute, with all that is said. The frigate that is worse: `close.py frigate-36 14 0 12 7 3.24 4.7`.
- `marks.py PORT...`: St Malo's mark, water and swings; then each port's mark and its source. `depths.py`: every port's depth on file against the chart's water.
- `plants.py NAME TREE_BEFORE_DARTMOUTH` (f545aab4): the names are in the file.
