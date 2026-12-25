# The scripts of VERDICT-20

They read and print, but for `plants.py NAME` (it changes the throwaway copy it is run in), `marks.py` (it writes `maps.json` beside you) and `let_go.py OUT PORT...` (it writes OUT). Run from the root of a tree, with Python 3.11.

- `sail.py in PORT DESTINATION SHIP WIND HOUR HOURS LAT,LON`: a captain bound in, sailed on past his anchoring. The must: `sail.py in rochefort royan frigate-36 290 10 15 46.0865,-1.3000`, on 3f89f4e3 and on 7bc346cc; the twelve are the cutter, the merchant brig, the topsail schooner and the frigate in winds of 260, 290 and 310.
- `let_go.py`: at each mark, the rule of the whole circle, my own count of the clear water, and a ship let go in eight winds.
- `marks.py`: old mark and new, the nearest dry ground, the bearings of the places about. `way_in.py PORT in`: the least water on each leg. `excepted.py`: the thirteen ports 7-1123 lets go.
- `sources_1.py` to `_3.py`: the pilots' words, looked up in `docs/references/pilots/`.
