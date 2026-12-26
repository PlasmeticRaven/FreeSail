# VERDICT-42: 57f1f5a9 (`claude/pkg-135-default`), two commits above f508a86d

**PASS on 57f1f5a9f270b5319891babb52c1a3071d913c73. No must.** Read 26 December 2026, on Python 3.11 and headless Chromium. The new view as the default was read at f508a86d (VERDICT-41); this is the difference alone.

## The ordinary road, played (TRIED, on both trees)
`tender.yaml`, the Amazon, in the page: `heave to`, `go to the launch`, `come alongside`.

| | f508a86d | 57f1f5a9 |
|---|---|---|
| in the launch, the new view | the Amazon still drawn, her caption and all her buttons, under "the Amazon's launch: a boat under oars, with no rig to draw" | the pane empty: no picture, caption, button or hint; the launch's name above |
| in the launch, `?view=plain` | empty | empty |
| the page opened again in the launch | empty | empty |
| `[`, a drag and the window sized in the launch | the Amazon still there | stays empty |

Come aboard again, on 57f1f5a9: the ship's view is back with her caption and buttons. Tried from off her, from her deck (it comes back to the deck's view), after the page was opened again in the launch, and in the plain view. No page error in any run.

## The new test (TRIED)
`test_with_no_rig_to_draw_neither_view_keeps_the_last_ship` fails on f508a86d's client (six things still shown) and passes on 57f1f5a9. It fakes the server's answer; the play above is the real one.

## The mended tests (READ and TRIED)
The four mended files run whole on 57f1f5a9 with two workers: 214, none failed; `test_ship_gl_frame.py` whole: 23 passed. Faults planted in a scratch copy, each put back:

| Test | What it protects | Still? | The plain road beside it? |
|---|---|---|---|
| `test_painter.py`, each hull's station painted from her own hull | a captain is drawn their own ship, never the player's | yes, every such check runs on both pictures | yes: `facing` 90 and no aim. The facing lost fails [plain]; the wrong stand fails [orbit] |
| `test_sail_keys_doors.py`, no id in labels or words | a seated model is not told a stranger's name or id | yes; the watcher now also reads what the new picture's page draws | yes. A stranger's true name in the caption fails [plain] in the plain drawing and [orbit] in the deck's |
| `test_mcp_server.py`, the chart and the view as images | the door gives images, drawn from the station's own ship | yes | **no**, see the edge |
| `test_server.py`, the launcher's picture | the flag reaches the painter | yes; no flag gives the new one | yes: `--picture plain` is a row of its own |

## EDGE (holds nothing)
- `tests/test_mcp_server.py:1832`: the plain picture's words and facing are no longer held at the MCP door, only the new default's. The plain road is held one layer in (`tests/test_picture_gl.py:659`, words and facing) and through the MCP bridge by `test_sail_keys_doors.py` [plain], which does not check those words.
- With the launch's mast stepped and her lug set, the page still says "a boat under oars, with no rig to draw". The same on f508a86d; not this change's.

## Not checked
The whole suite and Linux's check (the candidate's own run); any browser but Chromium; the observer's page with no ship followed, which the same mend also touches (READ only, `client/app.js:1203`).

Probes: `reader/probes/p44/`.

## ADDED, 26 December: 1cf6a67e6 (tests alone, one commit above)

**PASS on 1cf6a67e6.** Three "against git" tests mended, with f5be9110 readable here, so none skipped (TRIED).

- At 57f1f5a9 all three fail; at 1cf6a67e6 all three pass.
- Each takes out one key by name, `lookout_m` of `main.mast`, held old beside new (none before; 10.1, 16.1, 17.15 now). The comparison itself is not loosened. The smack's text comparison takes out her new key's line and one sentence, each found exactly once.
- Six faults planted in each ship's file, one at a time, 18 in all, every one caught: another figure of the same mast, a figure of the next spar, a sail's area, a second new key on the mast, `lookout_m` on another spar as well, and another figure for `lookout_m`.
