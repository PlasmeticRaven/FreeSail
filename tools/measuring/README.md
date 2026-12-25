# Measuring scripts

Small programs that sail a ship down one road and print what they see. They are for a builder's or a reader's own look, old beside new, and no test takes a figure from them. They only read and print: nothing is written but to a folder named with `--out`.

| Script | What it measures |
|---|---|
| `midwork.py` | Orders given while a sail is still coming in, and every line said. It judges nothing: it is for two trees compared |
| `midserve.py` | In those same states, whether the orders a refusal names serve her: each given to a copy and followed for 25 minutes |
| `astray.py` | Whether an order to lie to puts her on record as hove to, and what `reduce sail` tells her then; and where each order it names leaves her |
| `scud_warning.py` | Carried fault 233: the warning to shift a lateen, said over and over before the wind |
| `berths.py` | How far from the mark a hull is laid up at each port, by the chart and the rule. Nothing is sailed |
| `two_trees.py` | Any of these over the same roads on two trees, and which roads differ |

`roads.py` is what they share: a ship by the wind in 15 knots, the gale come on, a copy to try an order on, and the orders read out of a refusal. Each script's `--help` has its arguments.

## Running a road

From the repository's root, with the installed command of the README done:

    python tools/measuring/midserve.py xebec --knots 45 --gusts 0.3 --seed 2

**A road is its arguments,** so to run one that someone else reports, copy them. Seed, gusts, wind, state and build make the same road on any machine. Say the build with the road.

**Another ship:** the four states that `midwork.py` and `midserve.py` sail are the xebecs', under one, two or three lateens. For another ship give her own with `--state`, the orders parted by `;`, and `--state ""` for all her plain sail:

    python tools/measuring/midwork.py polacre --state "" --state "take in the jib; take in the mizen"

An order there that she refuses stops the run and says so.

## Old beside new

    git worktree add ../old 21d38e8c
    python tools/measuring/two_trees.py ../old . midwork.py --road "xebec --knots 35" --show 10

Both trees are sailed by this folder's script, each with its own game and its own ships; the old tree needs no copy of the folder. It must have `replay.trial_copy` (package 118).

## Three ways these have misled

1. **"The same on both trees" from a road that never met the change.** Thirty gale roads once read the same because each order was given when the hands were done, and what had changed was said only while they were at work. Run a ship the change is meant for as well, and see that she differs.
2. **Two runs cut off by a time limit,** which differ by where each stopped. `two_trees.py` calls such a road NOT WHOLE and does not compare it.
3. **A state she was never in,** because an order that leads to it was refused and nobody read the answer.

## Roads that show carried fault 233

| Road | What it shows, on the trunk at 4c87ac4f |
|---|---|
| `scud_warning.py xebec --seed 2 --gusts 0.3 --knots 45` | 1,067 warnings in the hour, one every 3 s; the shift refused, "lies to leeward of its mast already"; `steer two points to starboard` ends them |
| `scud_warning.py xebec --seed 2 --gusts 0.3 --knots 40` | 630, one every 4 s; the shift taken, and 9 in the hour after |
| `scud_warning.py xebec --seed 7 --knots 45` | none: in a steady wind she runs with it 165 degrees off |
