# Report: no other site may show the game in a frame (carried fault 397)

*Gate 8b, by itself, by the lead's nudge 584. The builder of the pages' rule. Branch `claude/pkg-90-no-frames`.*

**The hash: `5bcfb490c188a10e734be1723b69e26ed4369e6f`, one commit on the trunk at `b3df5807`. NAMED, 25 December 2026, by the ships session to the lead.** Seen on Linux here and on Windows at the owner's PC. Its check in the cloud was stopped unfinished, and the whole run of the combined stage it rides stands in for it. Whatever stands above it on this branch is this report alone.

## What it claims, for its reader

1. Every http answer that the game's server or the console's doors give carries `Content-Security-Policy: frame-ancestors 'none'`, once: pages, readings, redirects, errors and refusals.
2. So no browser that knows the phrase shows a page of the game's inside another page, whosever that page is.
3. Nothing else is changed: each answer has the status it had, and nothing a page loads is touched.

It is `freesail/ui/guard.py` (29 lines more) and one test, `tests/test_no_frames.py`. The rest of the pages' rule is not in it.

## The trial, old beside new

Another site lays the harbour over a page of its own, wholly transparent, so that the player sees only that site. The presses are real ones of the mouse on the outer page, in Chromium. The game has a minute in it that isn't saved.

| | The trunk, `b3df5807` | `5bcfb490` |
|---|---|---|
| Three presses: the stations' tab, the captain's tick, "start the API door" | The page asks the server for the API door at the captain's station | Nothing is asked |
| Three presses: the game's line, "end the game", "end it, losing what is not saved" | The game is ended | The game is in play, its minute with it |
| Each of the four pages (the game's, the harbour's, the library's window, the painter's) in a frame, from a site at another address | All four shown | None shown |
| The same, from a site at the same address and another port | All four shown | None shown |
| Each of the four opened by itself | Opens | Opens |

I stopped the request for the door in the browser, on both, so that no door was started and no model was asked anything.

## Two things I found on the way

**The phrase isn't where I had it in the held draft.** There I put it in the guard, among the app's middleware. But the web framework answers an unhandled error ("Internal Server Error") from outside every middleware that an app adds, so that one answer would have gone without it. Here it is put around the framework's whole stack (`Unframed`, in `guard_app`). It is still `guard.py` alone. The held draft has this fault, and takes this layer when it is joined.

**Nothing of the game's own shows one of its pages in a frame.** I looked through `client/`, `freesail/`, `tools/` and the documents the library shows for a frame, an object or an embedded page, and found none. Opened in the browser, each of the four pages has no frame in it. The harbour opens in a tab of its own.

## The test

`test_every_answer_of_both_servers_lets_no_other_site_show_it_in_a_frame`, in the quick tier. It asks the game's server for each page (any page put in `client/` later is asked too), a reading, a file, a redirect, a page that isn't there, a wrong method, a wrong order, an order without the page's mark, a request under another host's name, and a route that fails. It asks the console's doors for all of those that they have. Each must have its own status and the phrase, once.

| Planted | The test |
|---|---|
| The phrase taken out | Fails |
| `'self'` in place of `'none'` | Fails |
| The phrase put inside the framework's stack, as in the held draft | Fails, at the unhandled error |
| The phrase put inside the guard | Fails, at a refusal |

It reads what the servers send. That a browser obeys it is shown by the trial above. A browser's test of it stands in the held draft, and comes with it.

## What was run

- **Both servers started from the command line** and asked over a real connection: the phrase is on every answer I asked for, 8 at the game's server and 3 at the console's doors, a 404 and a refusal at each.
- **The cloud's versions of the web framework** (FastAPI 0.168.4, Starlette 1.11.2, uvicorn 0.58.0) beside the ones here (0.167.0, 1.7.0, 0.54.0): the new test with the quick tests of the server and the console, 72 passed.
- Lint and format are clean.
- **704 passed on `5bcfb490`, none failed and none skipped** (this container, Linux, Python 3.13, both tiers, with Chromium; ended 09:08 UTC):
  - 667 in 9:34, 64 of them slow: the new test; the server's, the console's, the harbour's, the painter's, the credits' (two files) and the downloads' tests; the pictures' (two files), the page keys', the clock's fault's and the browser probe's (two files); the doors' (the agents', MCP, Claude's, the wardroom's, the sail keys' two files); and the ship's view's frame.
  - 37 in 4:12: the known truths on the guard, the pages, the doors, the harbour, the browser and the servers.
- **On Windows, at the owner's PC, run by the ships session and given here by its account:** 18 files with their slow tests and a real browser: 688 passed, 3 skipped, 1 failed. The new test passes there, and so do the guards that read the whole tree. The one that failed is truth 7-808, for want of leave to make links on that machine. It fails there on the trunk as well.

## What was not

- **The cloud's check of this hash, 2672 (run 51758556228).** The cloud was full, and I stopped the check at 09:48 UTC, as asked, and read that it had ended. Five of its six jobs had not begun. The sixth, Windows shard 0, had run for 29 minutes and gave no count. So the rest of the quick tier has not been seen on this hash on either system, nor anything on Python 3.11: that is the stage's whole run to show.
- **Firefox and Safari:** only Chromium is here. [Can I Use's table](https://caniuse.com/mdn-http_headers_content-security-policy_frame-ancestors) has the phrase whole in Firefox from 58, in Safari from 10 and in Chrome from 40. Internet Explorer never knew it.
- **The question Chrome and Edge now put** before an outside site may open a page on the player's machine. The phrase doesn't lean on it.
- **Two answers that aren't the game's to give** don't carry the phrase: the server program's own "Invalid HTTP request received." to what isn't http at all, and its empty 403 to a socket refused. Neither has anything of the game in it.
- **A program that shows web pages inside a frame of its own,** as some editors' built-in previews do, will show nothing of the game. A browser is not affected. I know of nobody who plays so.
