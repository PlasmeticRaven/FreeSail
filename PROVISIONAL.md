# A provisional build for the owner's own play: not a gate, not the trunk

Put together by the lead on 18 December 2026 at the owner's ask ("merge a provisional version of the gate with what is in right now, even if just for my personal playtesting and not an official gate or full merge ... I'm willing to accept most existing faults as carried for the sake of the merge"). Nothing here has passed the gate as a whole. The trunk is `claude/dreamy-darwin-d77nty` and is not changed by this branch.

## What is in it

The trunk as it stood at cfccac0c (the tartane, the polacre with her clew on her rail, the outside agent's door and its follow-up, the chart's coast steps), and on top of it, each merged by its hash:

- **The view, steps 3 to 7** (8f2ed8e3): the true sun, the frame, the settings, rounds and flags and night signals drawn, the other ships in sight at their true places, the coast in sight.
- **The xebec** (4acbbc7f): `data/ships/xebec.yaml` and `data/ships/merchant-xebec.yaml`, chosen in the harbour like any ship.
- **The lateen ships' order words and their follow-up** (12b521c5, which holds b9e0762d).
- **Package 134's mend for a ship already lying in her port** (f93bb29d), in its first form.
- **Package 138's two small hashes** (f2a710bd, c9a70ff2): what a load says when a replay parts; a checkpoint that reads back after a boarding.

## What it was checked by

Lint and format clean; all 26 ship files match their generator; the whole suite collects; the thirteen browser plans pass; the tartane's, polacre's and xebec's fast tests, the view's browser tests and the harbour's tests ran. **No whole run.** Four tests fail on this branch and are not faults of play: the xebec's tests pin sentences the follow-up has since made better. The conflicting pins of four test files were taken from one side when the branches were joined, so **the tests are not a measure on this branch**.

## What is known to be wrong or missing, accepted for this build

- **The view is at step 7 of 9.** The coast is drawn from real heights wherever the chart holds them: the whole Western Channel (48 to 51 N, 7 to 3 W; finer about Falmouth, Plymouth, Dartmouth, Brest, Roscoff and St Mary's) and Cartagena; elsewhere it is a level stand-in shore. (Corrected 19 December: this note first said Cartagena only, which was the lead's error; the Western Channel's heights have been in this build from the start.) Not in it: the chart's step 4, still building, which lowers the too-deep soundings (the road of Bas is still 6.2 m here, to be 3.6 m) and raises the drying ground. Six things the lead has ruled mended before step 9 are still in: the coast is served by night as by day; a far ship is hull down only while a coast is drawn; a failed ask of the page's is asked again every frame; what the page is sent of another ship holds her name and her guns' state (the picture shows neither).
- **The sails' keys are not in** (carried fault 127): with them `come alongside the <name>` was refused.
- **Saves** (carried fault 148): a game saved under an older build, loaded here and saved again, can come back with its stations silent. Keep the original files and do not save over them. A game begun on this build is not touched by that.
- **The world's traders:** a far trader already lying in her port still stands out to sea and back (the mend's second coming is with its builder); an order that turns the ship can wait behind a standing order's bracing (carried fault 147); a plan can be laid across a shoal (carried fault 149).
- **Not in:** the test suite's count and the nightly run; the chart's depth step; anything named after 23:50 UTC on 18 December.
