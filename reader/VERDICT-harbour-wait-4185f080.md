# Second reader's verdict: 4185f080, the harbour's browser test waits for the game in the page (carried fault 189)

**PASS. No must, no should, two mays.** The whole test, run alone: 8 of 8 passed on the commit, 1 of 8 on its parent 6596016b. OBSERVED unless I say READ.

## c. The counts

`python -m pytest -p no:cacheprovider -o addopts= --slow -q tests/test_harbour.py::test_in_the_browser_a_game_is_started_and_the_four_scenarios_round_trip`, two of each tree at once on a machine of four cores, Chromium by Playwright:

| | load | 4185f080 | 6596016b |
|---|---|---|---|
| nothing else running | about 3 | 2 of 2 | 0 of 2 |
| three burners beside them | 5 to 8.5 | 6 of 6 | 1 of 6 |

Every failure on the parent was the same: `assert 'schooner' in ''`.

## a. What it protected, and is any of it given up?

At its end the test holds three things: the game's page opens on the game started; the ship's name there is the schooner's; no script on the page met an error. All three stand word for word.

I started a game from the harbour as the test does, then opened the page with its line to the server in my own hands and changed what came down it. Each case met the old wait and the new, with the two assertions after it (the limit cut to 12 seconds):

| What the page was given | old wait | new wait |
|---|---|---|
| all as it is | passed | passed |
| the first message 1.5 s late | **failed**, name empty | passed |
| a snapshot first, the first message late | failed, name "Speedwell" | the same |
| a snapshot and never the first message | failed, name "Speedwell" | the same |
| the first message with an *empty* snapshot | failed, by the page's error | the same |
| with *no* snapshot | failed, by the page's error | failed, by the limit |
| with no ship | failed, name "Speedwell" | the same |
| with no log | failed, name empty | failed, by the limit |

**A snapshot from something other than the first message** does satisfy the wait. It does not pass the test: the name is then bare, with no "schooner" in it. And the server sends the first message before anything else on each line (READ, `freesail/ui/server.py`, `ws`).

**A stale snapshot from the game before:** not here. The test comes to the page by a new address, so its state starts empty, and this test's last game was started long before (READ).

**An empty object there:** it satisfies the wait, and the page's own error fails the test.

**Is the race gone?** Yes. The name is written before the snapshot is kept, in one handler, and the wait cannot look between them (READ).

## b. A page that reconnects

| | old wait | new wait |
|---|---|---|
| the line closed *before* the first message, once | failed, name empty | **passed**, after 2.3 s |
| closed before it every time | failed, name empty | failed, by the limit |
| closed *after* it, once | passed | passed |
| told to load itself again just after it | passed | **failed**, name empty |

- **It cannot hang** past its limit of two minutes.
- **The one catch that is gone** is the first row: a page whose first line drops, and which then connects by itself. The old test failed it by accident, as it failed a sound page. The page does recover, and the test never said it held the line. I count it no loss.
- **The last row** is a race the new wait does not close: the page has its game, is told of a new one, and loads again between the wait and the reading. It cannot come in this test, where no game is started after the page is opened. It could in a test that borrows this wait just after starting one: the first may.

## d. A plant of my own

The four rows of the last table, and "a snapshot first", are not among the first reader's four. The nearest to a real fault is the snapshot before the first message: caught by both.

## e. Is the bare timeout worth mending in this commit?

No. In the two cases where the wait now ends by its limit, the old test failed at once: once naming the error, once saying only that the name was empty. So little is hidden that was told before, and the price is two minutes on a page that is broken anyway. If someone is in `own_page.py` next, a small helper that waits and, on the limit, says the page's errors would serve every test there. It should not hold this.

## MAY

1. A word beside `GAME_IN_THE_PAGE`: it is for a page opened on a game already started, and not for one that a new game is about to reload.
2. The number in its comment (301 for 189), as the first reader says. The commit's message has it too, and that will stay.

I agree that the two other tests that wait for "connected" alone are not this commit's. The two places in `test_harbour.py` ask the server's own state after it and not the page (READ), so they do not have this fault.

## Not checked

The rest of `test_harbour.py` on this commit. Any browser but Chromium; Windows. The cloud's run.
