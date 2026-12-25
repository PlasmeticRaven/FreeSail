# The scripts of VERDICT-14

They read and print; `cells.py`, `streams.py` and `pinned_day.py` also write a file of figures where you tell them, and `plants.py` changes the copy it is run in (use a throwaway one). In `cells.py` and `edges.py` put your own folder for `TREES` (it holds the two trees, `b14` = f545aab4 and `s14` = 24f64e63) and for `OUT`.

- `cells_by_file.py BASE STAGE`: which tiles and heights changed, and where.
- `cells.py`, then `edges.py`: how much changed; the steps at the edges and at the seams; the coarse grid against the fine.
- From the root of a tree: `river.py` (depths about the anchorage, ships at their swing); `tracks.py` (the least water along the tracks, Imray's marks, the line off Battery Point); `streams.py OUTFILE`; `pinned_day.py test_known_truths:gate_5c_merchant OUTFILE`.
- `plants.py NAME BASE`: the names are in the file.
