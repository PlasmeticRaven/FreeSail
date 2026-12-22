PASS, PASS and PASS: the line that names a damaged tile's layer, the sun's test, and the pattern in the window's test. No must and no should.

Read at aae3bb8e and 57f998e0; Linux, Python 3.13, 4 cores. I have no Windows here: what I say of it is from paths written as Windows writes them.

## 1. The line, `_files_why` (`freesail/api/viewer_coast.py`): PASS

- **What I did:** every heights tile of channel-west's manifest, in the chart's own three kinds of message, under six install folders: with blanks, on a share, with a drive's letter, and with folders named "2" and "1s" above the true one. Each was tried in both systems' slashes, and as Python quotes a path. 2,700 messages. OBSERVED.
- **What was said:** "a heights tile of layer 1s (or 2) is damaged (or missing)", rightly, in all but the case below. Never the path, never the tile's name.
- **A wrong word can be had from one odd place only:** a folder above the chart whose own name holds ".npz" (`C:\a.b\old.npz.d\...`). The pattern stops there and says "layer a.b", which is a folder of the player's. The old pattern does the same with "/". Nobody will have it.
- **May:** `\.npz(?![^\s/\\])` after the name, or the last match for the first, would close it.
- The two damaged-tile tests pass here.

## 2. The sun's test (`tests/test_ship_gl_frame.py`): PASS

**Is a catch given up? In principle a narrow one; of the faults I could make, none.** What it protects is still held:
- **Never past the last served:** in the live run. The bound is every sun served since the clock was let go, and the test now asks that their bearings go one way, so the last is the bound.
- **Between the suns it was served from:** by the page's clock turned by hand, minute by minute, which is closer than "the last three" was.
- **How far behind:** by hand, and by the loop.

My own faults in `client/app.js`, the new test and the old one beside it (OBSERVED):

| Fault | New | Old |
|---|---|---|
| ten minutes behind | caught, by the loop | caught, live |
| further behind the longer she is watched | caught, by the loop | caught, live |
| eased over ten minutes and not one | caught, by hand | caught, live |
| where the bearing is served alike, the sun left where it was | caught, by the loop | caught, by the loop |
| a minute ahead | caught, live | caught, live |
| past the served by a twentieth | caught, live | caught, live |

- The fourth I made for the gap the builder names, since only the live run serves one bearing twice. It was caught all the same.
- **What is left:** a sun that lags only when the server's snapshots come in a way neither the hand nor the one standing snapshot gives. I could not make one. It is a fair price: the old window failed a sound view.
- **The builder's cause is right by reading:** `takeSun` eases from the sun drawn, so a repeated bearing is neared and not reached.
- The new test passed on a quiet machine, and once with eight busy processes beside it.
- **May:** only the bearings are asked to go one way. The altitudes are bounded by the highest and the lowest served; near noon the highest need not be the last.

## 3. The lead's line, the address in capitals (`tests/test_window_and_never_a_hand.py`): PASS

- **Does it hide anything? Nothing that is there today.** I listed what the pattern takes out of the watched encounter's 389 notes: 36 pieces, each one an address, between " at " and ">". OBSERVED.
- With the wider pattern the clean test passes, and three faults are caught: a count left in her notes, a note written as a hex number, and her head turned by a thousand-millionth of a radian.
- **What it could hide one day:** a note that keeps a number written as `0x...`, where only the number differs. The old pattern hid that too, in small letters. **May:** ` at 0x[0-9a-fA-F]+` takes out the addresses alone.

## Not checked

- Windows itself; the cloud's run; anything of the stage but these two commits.
