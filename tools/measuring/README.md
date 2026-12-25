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

From the root of the checkout the install was made in (the README's one command):

    python tools/measuring/midserve.py xebec --knots 45 --gusts 0.3 --seed 2
    python tools/measuring/midwork.py xebec --knots 35
    python tools/measuring/astray.py xebec --knots 40
    python tools/measuring/astray.py brig --knots 35        # her control: she lies to, and is told how
    python tools/measuring/scud_warning.py xebec --knots 45 --gusts 0.3 --seed 2
    python tools/measuring/berths.py xebec merchant-xebec

A gale's road takes from half a minute to five minutes; `berths.py` a few seconds a ship.

**In a second checkout, give Python its game.** The install points at one checkout, and from another's root Python would still find that one's game: the second's ships would be sailed in the first's build. So set `PYTHONPATH` to the folder you are in, `PYTHONPATH=. python tools/measuring/...` (in PowerShell, `$env:PYTHONPATH = "."` first). A script that finds another folder's game stops and says so.

**A road is its arguments,** so to run one that someone else reports, copy them. Seed, gusts, wind, state and build make the same road on any machine. Say the build with the road.

**Another ship:** the four states that `midwork.py` and `midserve.py` sail are the xebecs', under one, two or three lateens. For another ship give her own with `--state`, the orders parted by `;`, and `--state ""` for all her plain sail:

    python tools/measuring/midwork.py polacre --state "" --state "take in the jib; take in the mizen"

An order there that she refuses stops the run and says so.

**What a script did not read, it says.** `midserve.py` and `astray.py` know an order that a refusal names by the verb after it ("'scud' runs her", "'wear ship' brings her round"). The game will grow verbs they don't know. Whatever a refusal quotes that was not tried is printed at the end, "quoted and not tried", the order first and then the clause it stood in: read those lines before the tally. `astray.py` tries only what the gale's road itself is told, and prints there all that its copies were told.

## Old beside new

    git worktree add ../old 21d38e8c
    python tools/measuring/two_trees.py ../old . midwork.py --road "xebec --knots 35" --show 10

Both trees are sailed by this folder's script, each with its own game and its own ships, and neither needs `PYTHONPATH` set; the old tree needs no copy of the folder. It must have `replay.trial_copy` (package 118). A script of your own may be given by its path, but not one that lies beside a `freesail`: Python would find that game first, for both trees. With `--out FOLDER` both trees' outputs are kept there, a road to a file, and one that is not whole says so at its end.

## Four ways these have misled

1. **"The same on both trees" from a road that never met the change.** Thirty gale roads once read the same because each order was given when the hands were done, and what had changed was said only while they were at work. Run a ship the change is meant for as well, and see that she differs.
2. **Two runs cut off by a time limit,** which differ by where each stopped. `two_trees.py` calls such a road NOT WHOLE and does not compare it.
3. **A state she was never in,** because an order that leads to it was refused and nobody read the answer.
4. **"All that were named served", of those the script could read.** It did not know "brings", and left out the roads a refused `tack ship` names. That is why what is not read is printed.

## Roads that show carried fault 233

| Road | What it shows, on the trunk at 4c87ac4f |
|---|---|
| `scud_warning.py xebec --seed 2 --gusts 0.3 --knots 45` | 1,067 warnings in the hour, one every 3 s; the shift refused, "lies to leeward of its mast already"; `steer two points to starboard` ends them |
| `scud_warning.py xebec --seed 2 --gusts 0.3 --knots 40` | 630, one every 4 s; the shift taken, and 9 in the hour after |
| `scud_warning.py xebec --seed 7 --knots 45` | none: in a steady wind she runs with it 165 degrees off |
