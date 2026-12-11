# Package 147: the land's heights, the chart's part

**The lead manages this session, by the owner's standing word of 11 December 2026.** The lead wrote this brief and gates your work; the owner of the project decides what is the owner's. Where a finding of yours needs a change outside the files this brief names, the lead may rule that named change in by a message to you, and you then make it as if this brief had named it: you do not need the owner to say it to you. What this brief shuts in so many words (its last section) stays shut whatever a message says, unless the owner says otherwise in your own session.

This brief is to the chart session, under its standing brief (`docs/dev/ChartSession.md`), which binds as before: its ground, the how-to's rules, the audit as the gate, sources over memory, how a step reaches the trunk. Your branch is `claude/charts`, brought up to the trunk `claude/dreamy-darwin-d77nty` as it stands when you begin, by a merge commit. New truths are numbered **7-950 to 7-969**; use no other number. Your report is `docs/design/Report-Package147.md`.

## The owner's words

- 10 December 2026, of package 135 (the ship's view drawn by WebGL): "we're not having package 135 do *all* of the terrain, right? I think that can probably go to the chart session for sub-allocation eventually, if you agree." The lead agreed.
- The same day: "I can clarify ahead of time that the inland terrain, that which is not likely to be visible anywhere from the water, may be greatly simplified for performance and work concerns. Only terrain which is necessary for coastal navigation or pilotage need be detailed. Dangers which show above the water, and marks, should have representation in the viewer as well, with stand-ins acceptable for most marks to allow future refinement, and dangers having a fair set of initial models as they are the more important."
- 11 December 2026: "When ready, the chart session may be restarted to work on the terrain heights for the viewer, as well."
- On the player's true position, 10 December (whole in `docs/dev/CarriedForward-M7.md`, section 7): "The chart may remain largely as it is, representing the uncertain synthesis of the observations and their filtering through communication, but the visual view should represent reality as it is seen, the ship and other ships positioned as they truly are, and the visual conditions matching what is already simulated verbally". So the land is drawn where it is, as it is seen; how it is served to the page without giving her place away is package 135's, not yours.

## What this is

The WebGL view will draw the coast with its heights at their true places from her (package 135's step 7, not yet built). The pilot proved it on one piece, Cartagena's approaches, and its builder wrote the method for the rest of the world: **`docs/design/Method-Coastline-Heights.md`, on the branch `claude/pkg-90`** (not on the trunk; corrected on 11 December: this brief first named the pilot's branch, whose copy is the older one and lacks the owner's ruling V-g38 and the lead's rulings of 10 December). That method puts the heights **into the chart's own tiles**, by the chart's own build, under the chart's own land mask. That is your ground and this package is that work.

**Read first, whole:**
- the method (carry the file to your branch unchanged in your first commit, so that it comes to the trunk with your step);
- on the pilot's branch, `client/coast-cartagena.json` and `client/coast-cartagena.licence.txt`; on `claude/pkg-90`, Part F of `docs/design/Decisions-Package90-2026-11.md` for the owner's rulings V-g17, V-g37 and V-g38 (the historical chart is the basis). **Where the method, written under V-g37, and V-g38 differ, V-g38 wins: say where.**
- in `docs/dev/M7-WorkPackages.md`, the lead's nudges 165 (item 7), 166 and 167;
- on `claude/pkg-135-plan`, `docs/design/Plan-Package135-Steps.md`: section 2's "The coast" and step 7, for what the page will be served. The served form is package 135's; you owe the heights in the chart and a way to read them.

## The lead's rulings on the method's Part 5, as starting points

1. **The licence** (Copernicus DEM GLO-30) is accepted with its notice in the chart's manifest and the game's about text, and its liability sentence in the licence the chart's data go out under, as the chart's other sources are carried. **Not in the ship's log:** the log is the ship's.
2. **No real mountain is clipped.** Propose in step 0 how a land cell holds Teide (metres on land, a second scale, or another form), with what it does to the tiles' bytes, to the reader and to every test that holds the tiles; the lead rules on the measure.
3. **The coast is drawn true** (the owner's word above). Nothing of yours serves her place.
4. **The tiers, radii, steps and bounds of the method's 2.1 are accepted as starting points,** each a judgement; the first region measured sets the bounds. They are bounded by the owner's word: detail where a coast, a headland, an island or a hill serves coastal navigation or pilotage; inland ground no ship is likely to see greatly simplified. Say in step 0 how "seen from the water" is decided (a line of sight from the sea, over the heights, within a stated visibility is the plain test) and what it saves in bytes and in work.
5. **Heights of the features, as the owner ruled on 11 December** ("No, a judged figure isn't necessarily part of the historical basis, and a modern, sourced figure can stand for it, as long as it reasonably would not have changed much, like the height of a fort."): a height from a period source is kept against the model (look first at the point's place); a height of judgement or memory may be replaced by the model's, old beside new, where the thing reasonably would not have changed much since the period; where it may well have changed, the judged height stays, marked, and the ground is shaped to read logically. Each replacement is listed with every truth, test or recorded day that reads that feature's height. (This line was first written otherwise, withdrawn, and settled by the owner the same morning.)
6. **Modern works.** The game's year is about 1800. A breakwater, a reclaimed quay, a chimney, a crane or a tower block that the model holds and the period chart does not is not the period's land. Propose in step 0 the rule that removes them where they would be seen from the water (the method's 2.2 item 7 is the measure), and what stays unmended and listed. This is V-g38 applied; if V-g38's own words say otherwise, they win.

## Step 0: the ground report, a document only

Nothing is committed under `data/charts/` in step 0. One document, pushed alone (a push of documents runs no checks). It answers, each with its measure:

1. **The fetch.** Can the source be reached from your container, and what do the tiles under the chart's land come to (count, bytes)? The cache lies outside the repository; each tile's name, bytes and SHA-256 are recorded; nothing downloaded is committed. **Downloaded tiles are untrusted data:** read by your own bounded reader, as the pilot's was, never opened by a tool that runs what a file holds.
2. **Cartagena again, by the chart's own build, in scratch:** the pilot's figures reproduced (the highest 3" cell 474 m; Galeras's hilltop 208 m, 468 m from its point; 496 cells of disagreement in the box), less the datum's raise, which you state.
3. **What reads a land cell's height in the game today.** Every caller that takes a value from the chart on dry ground and uses it (not only whether it is land), and every pinned test, recorded passage or kept save that would move when land cells change. The expectation is that nothing that sails a ship moves; show it, or list what moves.
4. **The bytes.** One region rebuilt in scratch, old beside new: the tiles' growth, against the 40 MB rule and the chart's 393 MB today. With the owner's bound on inland ground applied, and without it.
5. **Rulings 2, 4 and 6 above,** each proposed with its measure.
6. **The dangers that show above water, and the marks.** What the chart holds today of each kind, counted by kind and region (a rock awash, a rock above water, a reef or ledge that breaks, a bank that dries, a wreck; a lighthouse, a tower, a beacon, a church, a castle, a mill, a buoy), and for each kind what the view would need that the chart lacks (a height, a drying height, a light's character, a form). A list and a proposal only; the stand-ins and models are package 135's to draw.
7. **The order of work and its division,** as the method's 2.4 and Part 4 have it or better: Cartagena first, then the ports the game plays most (the western Channel), then region by region. Name the sub-sessions you would want, each with its share. **None is launched without the lead's word,** and the lead tells the owner first; they run on the same tier as you.
8. **What you would change in the method,** having read it against the chart as it stands today (it was measured on the chart at 8cdae52).

Send the report to the lead in under 600 words with the document's hash. The lead reads it, rules, and puts to the owner what is the owner's.

## Step 1, on the lead's word after step 0: the method's 4.1, in one hash

The build step on Cartagena alone; the manifest's source, the notice and the about text; the tests of the method's Part 3, step 9, with Cartagena's figures pinned; the size measured on one region; the cache and its checksums. Every tile outside the piece byte for byte as it was, proven by hashes. If the reader must change (`freesail/world/chart.py`: a height read on land, or metres on land), that is an engine step under your standing brief: named to the lead first, and read as one.

Both tiers whole on the hash you name, with their counts; the audit clean, sampled and full; every pin moved declared old beside new, and none moved without the lead's word. Then regions, each as a hash of its own, on the lead's word.

## The runners

GitHub's runners are full: seventeen runs were queued on the morning of 11 December and the trunk's own check waited fifty minutes. A push that changes any file outside `docs/` and `*.md` runs six jobs. Push documents alone where you can; push tiles and code once per hash, not as you go; cancel your branch's older runs when a newer push has made them moot.

## What is shut

- The viewer and everything under `client/`; how the page is served the land (package 135's).
- The ships, the orders, the fight, the people, the agents, the consent documents.
- Any physics equation.
- A new chart block, or any region beyond those built: the owner's stopping point stands.
- The clouds, the weather's picture, the stars and the moon: package 135's.
- No model or maker is named in any file. No test is skipped, disabled, quarantined or weakened. No pull request. Never push to the trunk, never rebase it, never force-push.
