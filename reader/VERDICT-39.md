# Verdict 39: what the load says of a prize's old captain, our prisoner (e67448853)

One commit of package 138's line, beside its parent 9618d177. Python 3.11.18, Linux. Read by rule 10. Stand-in models alone.

**PASS for e67448853, on what it claims,** by the lead's ruling of 12:46 UTC on my early word: the finding below is no standard case and is no worse than the trunk, and does not hold it.

## What was tried

Saves made by the trunk (61a9b619), an older build, by its own play (`make.py`); each opened by its checkpoint on the parent and on the commit (`openit.py`).

| The save | The parent says | e67448853 says |
|---|---|---|
| a ship taken by us, Mr Ward in command, her old captain (a model's) brought aboard us | "... held, and an older build left it marked so that nobody commanded her. The rules-based captain stands aside now." Untrue: he commands her | "The X's captain's station was marked by an older build as held by one who has it no longer, and nobody commanded her. The rules-based captain has her." True |
| a captain visiting us | he stands in "while her captain is away" | the same |
| a captain in his boat; ashore; at home; none held | nothing | nothing |
| a prize whose master is a model's officer, her old captain aboard us | nothing, and it is that officer's | the same |

- **Said once** (TRIED): saved again and opened, nothing more is said, and no log is changed.
- **`tests/conftest.py`** (READ, and the file collected): five lines, two names added to `SLOW_TESTS`, the list of tests left out unless `--slow` is given. No fixture, marker, path or default is touched, and no other test sees a difference.
- **The new test** fails in both its cases with the twelve lines out (TRIED). The file whole on the commit, slow ones in: passed.

## A finding: she is taken, and her old captain is still aboard HER

`prizes.possess` leaves him confined in her own cabin, his seat still at her captain's station. The commit does not reach that case, though its docstring says that a prize's old captain "is not taken to hold her".

- **In play** she is marked as nobody's, and her rules' captain sails her for her prize master.
- **Saved by this build and opened by it** (TRIED, on the parent, the commit and the merge above it, 90a3c854): `h._sync_captain()` marks her as held by the prisoner, and nobody commands her.
- **The load says** "The X's captain's station is held, and an older build left it marked as held by nobody, so that the rules-based captain went on with her business. He stands aside now." No older build had her, and the prisoner does not hold her.
- **Its size** (`same2.py`, a stand-in that answers and stands by): she lies hove to by an order for a watch, and the two games are alike for four hours. Then the one never saved makes sail in company with us, and the one opened lies there: 467 lines in her log against 73 at six hours. Where the model is silent, she comes to be marked "stands in" within the hour, saved or not, and I saw no difference in two hours.
- **On the trunk** she is marked as held in play and after a load alike, and nobody commands her in either for the five hours I ran. So this line is better in play, and no worse after a load.
- **A save of the trunk's** of the same case opens with nothing said and nobody commanding her, as it was on the trunk.

**Least mend, tried in a copy,** in `with_a_captain_at_load`, in place of the bare `h._sync_captain()`: ask who holds her captain's station (`hers.stations.holder(CAPTAIN)`). Where he is this seat's own person, or nobody is, `_sync_captain` as now. Where he is another, and no other seat not released is that holder's at her captain's station (`own_post`), her three marks are put to False; where another seat is his, nothing is touched. The commit's own words then follow by themselves. With it:

- the game saved and opened is the one never saved, place for place and line for line, for six hours, and the load says nothing;
- the trunk's save of the same case opens with her rules' captain in command and the commit's true sentence;
- every row of the table above is as it was.
- `test_captain_away_at_load.py` and `test_captain_away.py`, slow ones in: 28 of the 29 passed, none failed, and one slow one was still running when I wrote this.

## Edge

- Every test of `test_captain_away_at_load.py`, all ten, is on the slow list, so no push check runs truth 7-1129.

The probes are in `reader/probes/p40`.

## Added: the mend of the finding, 7424365b (26 December)

**PASS for 7424365b,** above 90a3c854.

- **My case** (TRIED). The ship taken, saved a minute after and opened in the same build: her marks are as in play, the load says nothing, and she is the one never saved, place for place and line for line, for five hours, making sail in company at the fourth (`same2.py`).
- **The trunk's saves** (TRIED). Of the same case: her rules' captain has her, and the load says so truly, once. Every other row of the table above is as it was: the captain visiting, in his boat, ashore, at home, none, and a model's officer as prize master.
- **The new test** (TRIED). Without the mend the case with a rules' officer of ours fails; the one with a model's officer passes without it, and is there to hold what was right. The file, slow ones in: passed.

Edges, one line each:

- Where the old captain's model never answers, she comes to be marked "stands in" in play; saved after that and opened in the same build, her marks are put right, and the load blames "an older build" for them. She is commanded all the while.
- Where he is no longer confined, and is still aboard her, she is marked as his again at the opening. I had it only by setting the mark by hand; I found no road of play to it.

## Added: the same at its root, 94a21b1d (26 December)

**PASS for 94a21b1d, on what it claims,** above 7424365b. One finding beside it, for the lead to rule on: it is worse than the trunk, on a road that I take to be no standard case.

**What it claims is so** (TRIED, `ways.py`). A ship we take, a rules' officer of ours in command, her old captain confined aboard her and his model answering, silent, paused, paused and resumed, let go, or seated again:

| | 7424365b | 94a21b1d |
|---|---|---|
| in play, an hour on | silent, paused, resumed, seated again: marked as his | nobody's in all six |
| saved and opened | marks moved, and "an older build" blamed, in those four | as in play in all six, and nothing said |

With a model's officer as her prize master she is that officer's in five of the six, in play and as opened, and nothing is said; the sixth, seated again, had not ended when I wrote this.

**The finding: the ship is RETAKEN, and her own captain has her again** (TRIED, `back.py`, `prizes.retake`). The game binds his station to him, and nobody tells her rules' captain. His model still has the seat, and she is marked as held by nobody:

| His model, while he was a prisoner | The trunk | 90a3c854 | 94a21b1d |
|---|---|---|---|
| answers | his | **nobody's, for the five hours I ran** | **the same** |
| silent | his | nobody's for less than an hour, then his | the same |
| paused | his, and paused | his, and paused | **nobody's** |
| paused and resumed | his | his | **nobody's** |

An order of his own is taken and does not put it right (`after.py`). Saved then and opened, she is marked as his, and an older build is blamed for it. In the one hour I looked at, her rules' captain gave no order over his head; that he is free to is READ, from the marks.

So 90a3c854 has the first row already, and this commit adds the last two.

**Least mend, tried in a copy:** in `prizes._free_people`, after `stations.bind("captain", captain, quiet=True)`, find the seat that has him (`harness_of(world, captain)`) and, where it is not released, call its `_sync_captain()`. He is no longer confined there, so the new question lets it through. With it all four rows are as on the trunk, at once and five hours on.

Tests on 94a21b1d, slow ones in, `test_captain_away_at_load`, `test_captive`, `test_prizes` and `test_captain_not_told`: none had failed, and they had not all ended, when I wrote this.

**Withdrawn.** The lead told me at 13:32 UTC that 138's builder had withdrawn both 7424365b and 94a21b1d at 13:15: its own reader had played the same retaken ship. 90a3c854 rides as named, and the marks go whole to a later hash. What stands above is the record of what was read. (My message to the lead said "three of them" of 7424365b, where it is four: seated again is the fourth.)
