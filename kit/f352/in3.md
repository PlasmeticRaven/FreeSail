# The 42 captains bound in (carried fault 352)

- **`runs3.txt`**: the runs as given to `kit/f359/bound.py`, one a line: way, port, port of
  destination (loaded beside it, else unused by a ship bound in), ship, wind in degrees from,
  hour of 12 June 1805, hours sailed at the most, and where she began. All are the merchant brig, at
  12 knots of wind with no gusts, making 4 knots, heading for the outer road, seed 7.
- **Run from the root of each tree:** `xargs -P 4 -I{} sh -c 'python3 bound.py {} | grep "^##"' < runs3.txt`.
- **`in3-wt-352b.txt`**: on 3f89f4e3 (52b30ddd with the trunk's 26809f6c merged in; the old marks).
- **`in3-wt-352.txt`**: on 7bc346cc (the same with 352's new marks), `claude/charts-harbours`.
- **`cmpin.py`** compares the two. It has the scratch directory's path in it; set `S` to this one.
- *Aground* means that her keel touched at any time in the six hours; *in port*, at anchor within
  1,100 m of the anchorage's mark; *anchored off*, at anchor farther than that.
- Old marks: 15 aground, 14 under way, 7 in port, 6 anchored off. New: 16, 10, 7, 9.
- **Two runs touch in the first five minutes** by where they began, not by how they came to an
  anchor: Lisbon with the wind at 261 and at 171.
