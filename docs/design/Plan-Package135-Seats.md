# Package 135, the seats' step: the plan

The pilot's builder, 10 December 2026, for the lead (nudge 170, item 1; the owner's note 18).
Nothing here is begun. Facts are the trunk's at 07220321; the measures were taken there.

**Added 11 December 2026 (the lead's nudge 189, fault 93): the log held to the readings' rule, in this step.** Step 1's report (section 4, on `claude/pkg-135-step1` at 8baf3b1e) found that a lookout's log line carries in its data a mark's true `distance_m` and its bearing to a tenth of a degree (`freesail/world/lookout.py`, `_line_data`). The page is sent the log (the hello's `log`, each event's message, `/api/log`) and the chart's places, so the log states her place to metres. Ruled:
- **The log sent to any client is held to the readings' rule** (package 37j). A lookout's line carries in its data what its words say: the bearing and the distance as the lookout judged them, to the fineness he could judge. The truth "for the record" stays on the game's side (the director's and a developer's tools), and is in none of the hello's `log`, an event's message or `/api/log`.
- **The same for what a seated model is served.** The step's report says whether a station's lines carry that data today. The models sailing alone (package 144) are not handed her place either.
- **The payload test's walk is widened to the log,** in every form the log is sent, and shown to fail on today's tree.
- This step carries it because it already changes what is served. It lands before the default view is switched; the old view has the same leak today.

1. **Base.** A branch from the trunk once step 1 has joined; ONE hash at the gate, gated as one
   that changes what a seat is served. It moves the rules' fingerprint (`freesail/` changes).

2. **The fault, as read.** `tools._picture` calls `pictures.paint` with no hull. The one
   painter (`server.Easel`) asks every open page, and the page paints the hull it follows from
   its own state: its snapshot, its drawing, its zoom, and the player's pencil
   (`map.js:1278` draws the marks in a picture too, though the server's note says no model's
   door sees them). A page cannot paint for another hull without being sent that hull's
   state, which is a leak to the player (rule 5). So no page paints for a station.

3. **The mend: a painter kept by the server.** `pictures.paint` passes the asking hull
   (`world.own`, which a station's tools read as its own) and the station. The painter builds
   that hull's own snapshot and drawing under `world.as_hull` and paints them in a headless
   browser of its own. The browser is started on the first picture and kept: Playwright's
   Chromium, else the machine's Chrome, else Edge. Its page loads today's painters from
   `client/`; the model's picture stays the SVG until its own step. The chart's region goes to
   it once a game. The socket never carries a picture request to a page again.

4. **Scope by file.**
   - `freesail/agents/pictures.py`: the hull and station passed; each picture keyed by both.
   - `freesail/agents/tools.py`: the station passed.
   - `freesail/agents/remote.py`: a picture fetched by its id only through the station that
     asked it.
   - `freesail/ui/painter.py`, new: the painter. `freesail/ui/server.py`: it replaces the
     Easel and its post route. `freesail/ui/console.py`: registers it for `--agents-port`.
   - `client/painter.html`, `client/painter.js`, new: the painters fed a request's data, never
     a socket. `client/app.js`: the page's picture code moved there. `client/map.js`: at most
     a way to hand it the chart.
   - `pyproject.toml`: Playwright joins the `agents` extra. Tests (item 6) and the report.

5. **What each seat gets.**
   - **The player's page:** what it draws today, the hull it follows. It is never asked to
     paint, and never receives another hull's state.
   - **A model's station aboard the followed hull:** today the page's chart and view. Now her
     own, from her own snapshot and drawing. The player's pencil is not drawn. A chart asked
     with no span is fitted to her track, not to the player's zoom. A picture is drawn with no
     page open, and never refused for a background tab.
   - **A model's station aboard any other hull** (consort, prize or enemy): today the player's
     chart and ship. Now her own chart (her reckoning, track, noons, bearings, soundings and
     her lookout's line), and her own ship (her rig, sails, heel, guns and damage).
   - **A hull that cannot be drawn** (asleep, a boat under oars, no spar standing): the view
     refused in words, with the readings. The chart is drawn.
   - **Where no browser can be started:** the words say so, with the readings. A door without
     images, the local runner, reads words as today.

6. **Tests.**
   - **New, fast:** a squadron with stations on three hulls and a recording painter. Every
     request is painted from the asking station's own hull: her id, her ship and her reckoning.
     **No station aboard another hull is ever served the player's page.** The page's socket
     never carries a picture request or another hull's state. Another station's fetch of a
     picture's id is refused.
   - **New, slow, with the browser:** the real painter, with no page open, paints stations on
     two hulls. The picture's own record names her hull and her centre, and no pencil marks,
     though the player has some. Each picture is over a floor of spread, with no bytes pinned.
   - **Moved, each declared old beside new with its assertions as strong:** the tests whose
     fixture stands for a page painting stand for the painter: `tests/messages_api.py`'s
     `page`, which two tests of `tests/test_api_door.py` use, and `tests/test_mcp_server.py`'s
     pictures test. `tests/test_pictures.py` proves the server's painter. The words for "no
     page open" become the painter's words.

7. **Cost a picture,** measured at 07220321 in software Chromium on four cores, the PNG
   included:
   - **The chart, 1200 by 900:** 13 to 22 ms median, 30 ms at most.
   - **The ship's view, 960 by 720:** 42 to 44 ms median, 86 ms at most.
   - **Her own data:** her snapshot 1.6 to 2.0 ms and her drawing 7.5 to 20 ms.
   - **Once a game:** the chart's 3.9 MB, and the browser's start (0.13 s here, warm).
   - **The browser's memory:** about 370 MB with the whole page, kept while the game runs.

   Today a station waits up to 5 s on the page while holding the World's lock; it will wait
   these milliseconds instead.
