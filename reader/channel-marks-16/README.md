# The scripts of VERDICT-16

They read and print. Run each from the root of a tree, with Python 3.11; `lay.py` stays beside the others.

- `lay.py out|in PORT,PORT|all 0.5,0.4,...`: the way laid from the port's file and the chart, turning at each mark as the captain does; the least water, dry land, and each danger with its nearest approach, its reach, and whether that is inside it. `table.py` sets `lay.py out all` beside the builder's table (put your folder for `OUT`; save the output there as `all.txt`).
- `count.py`: the 37 and the 41. `traps.py`: what each mark is held to. `from_the_road.py PORT...`: marks astern of a ship in the outer road. `dangers.py NAME...`: a danger's head and the tide.
- `sail.py out|go|in PORT DESTINATION FIGURE|- WIND HOUR [SEED] [METRES BEARING] [-v]`: a schooner's captain. `out` weighs from the berth; `go` starts there under sail, with the port's track laid in his plan; `in` comes from sea. The figure is put on the port in memory. `ON=1` before it keeps her going when she is clear.
