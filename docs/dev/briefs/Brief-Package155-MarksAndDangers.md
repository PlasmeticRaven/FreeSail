# Brief: package 155, the marks and the dangers drawn

*The lead, 1 January 2027. Branch: `claude/pkg-155-marks-and-dangers`, cut from the trunk `claude/dreamy-darwin-d77nty`. Read `docs/gates/README.md` rule 12 first: this brief says what is wanted and what must not be touched, and leaves the building to you.*

## The owner's words

21 December 2026, whole: "I think, once I have run the real gate with the Western Channel land, and we've determined our good procedure for building it, we should utilize some of the usage this week on starting to build out the heights more generally, as well as starting with the stand-in marks and dangers."

A few minutes after: "Also, we might use the stand-in marks and dangers as a small sort of pilot for [the model the owner named]'s 3D capabilities. When we book that, encourage the builder to detail nicely, and fill out marks and dangers where they judge it relatively simple to do with a variety of models/representations."

1 January 2027: "Is there any session working on the mark and danger models? We could get started on that if not, I think, unless you see a blocker for it."

The method's own line (`docs/design/Method-Coastline-Heights.md`): "Dangers above water are drawn, first, with a fair first set of models. Marks are drawn, with stand-ins acceptable for most, at their true places and heights."

## What is wanted

In the ship's view (the page's WebGL view), the marks a pilot steers by and the dangers that stand above water are drawn as models, each kind its own model and not one shape for all: a light, a tower, a church, a castle, a beacon, a mill, a sea mark; a rock standing, a rock awash, a ledge that dries. Drawn with care and in variety, at their true places and heights, and filled out wherever you judge it simple to do well. The owner judges it by eye: it is a trial of what can be drawn.

What stands today, for you to read and not to take as a plan:

- `data/charts/features/*.yaml`: the chart's features, each with its kind, place, source and often its height. By kind today: 320 anchorages, 307 headlands, 254 towns, 194 islands, 152 rocks, 131 lights, 129 castles, 88 hills, 75 ledges, 57 shoals, 53 towers, 38 churches, 24 banks, 18 drying, 11 marks, 3 beacons, 1 mill, and others.
- `freesail/api/viewer_coast.py`: the coast served to the view in the ship's own frame; its stand-in raises a headland, hill, island, mountain, peak, cape or cliff as a plain rounded rise, with no name served.
- `client/shipgl.js`: the view; its section "the coast" draws what is served.

## What it must be true to

1. **The view shows what the eye sees, and the player earns what is known.** A mark or a danger is served and drawn by the same rule as the coast beside it: in her frame, within the visibility served, by day and by night as the eye would have it. No name, no kind and no place on the globe reaches the page that the game does not already serve to that deck. A rock that the chart knows and the deck cannot see is not drawn.
2. **1805.** A feature is drawn as its own entry has it in the period. Many of the chart's lights were lit long after (their entries say when): a light that was not there is not drawn as a light, and one that was shows by night as it showed then. Where an entry does not say enough to draw it truly, draw the plain kind and list the entry.
3. **True place and height.** From the feature's own figures. Where a height is wanting, list it for the chart session; do not invent one into the data.
4. **The frame's cost.** The view has a budget; measure what your models cost with many in sight and say the figure.

## What must not be touched

- The physics, the saves' road, anything of consent or the seats, and `docs/agents/consent/`.
- The facts of the chart's data: kinds, places, heights and sources are the chart session's. What you find wrong or wanting, list in your report; I pass it on.
- The ship's own drawing in `client/shipgl.js`. Two other builders are in that file now (the view's walls and ports; the guns and their carriages). Put your models and their drawing in files of your own, with the smallest hook into the scene that serves, and say in your naming exactly which lines of shared files you touched. Whoever reaches the trunk second merges the trunk and joins; you take nobody's unmerged hash into your line.
- Ship files go only through `tools/gen_ships.py`; you should not need them.

## How it is built and named

- Work as you see best. While building run the tests you add, the files of the code you touch, lint and the guards; no long suite. Browser tests use the machine's own Chromium (`/opt/pw-browsers`); do not install a browser.
- **Pictures first.** As soon as two or three models draw (say a light, a tower and a rock), push pictures of them seen from a ship's deck at a believable distance, by day and by night, into `docs/playtests/2027-01-package-155/`, and send me word: the owner steers the style before you fill out the rest. Then pictures of each kind when the set is done.
- Name ONE hash for the bundle with a list: what is drawn, by kind and count; what is left plain and why; the figures of cost; what ran and what did not; every line of a shared file touched; what you listed for the chart session.
- One reader reads it (the view's reader), and the owner looks.
- Served and written text is in the game's own world and voice. In the repository's prose use no dash as punctuation and no gendered pronoun for the owner, a reader or a player. Write no model's name or identifier, and no path of anybody's machine, into anything pushed. Keys and secrets never.
- You push only to your own branch. You report to the lead by the Claude Code Remote tools: `create_trigger` with `persistent_session_id` "session_01DTAvj6mwzAZMm2fER1Bi3U", `initiation` "human_request", a `name`, no `run_once_at` and no `cron_expression`, and your whole message as `prompt`; then `fire_trigger` with that trigger's id and nothing else. Say only what you read or tried, and say plainly what you did not.
