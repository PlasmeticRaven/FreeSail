# Package 135: the page's keys

A page of the plan (`docs/design/Plan-Package135-Steps.md`), asked before step 3 is built by the
lead's nudge 206, with the owner's word (Part F V-g47):

> "For most of the viewer settings currently on hotkeys, they can be moved to the harbor settings
> as visual settings, except for things like the orbit lock which can be an in-page toggle. We
> should aim for fewer hotkeys, as they tend to be accidentally hit while typing outside the box
> accidentally, the game focusing on typing quite often."

And by nudge 207, the owner's exception: "The brackets can be an exception, they're never used in
orders, and they're fine for turning the view in increments."

**The rule this page applies** (nudges 206 and 207):
- **The game is typed.** A key pressed outside the order box must not change what the player
  sees or does.
- **A key that stays** is one that is never typed in an order, and the page says it.
- **What is drawn is a visual setting** in the harbour's settings, kept with the player's other
  settings and read by the page when it opens. For testers, the address's switches stay, as the
  pilot had them.
- **What a player changes while looking is a control on the page,** seen and clicked: the orbit's
  lock above all, and the fixed view and back if that stays a choice. The drag, the wheel and the
  double-click are the pilot's and stay.
- **A change to the old view's keys** is a small hash of today's view, and comes to the lead
  first.

**Read from:** today's page at the trunk's 989e6df (`client/app.js`, `client/index.html`,
`client/harbour.js`, `client/map.js`); step 1b at 54731515; the pilot at 409042f, whose
`client/app.js` is unchanged at its branch's head.

## 1. Where the page binds keys

- **The order box** (`client/app.js`, the command line's `keydown`): its own keys, while the
  player types in it.
- **The harbour's door** (`client/harbour.js`, `.door-say`): Enter says the line. A box of its
  own.
- **The page outside the boxes** (`client/app.js`, the document's `keydown`): every other key
  below. It does nothing when the key comes from an input, a text area or a list, or with Ctrl,
  the command key or Alt held.
- **The pointer:** the chart's drag, wheel and clicks (`client/map.js`); in the pilot, the orbit's
  drag, wheel and double-click (`orbitControls`). These are not keys, and stay.

**Found:** `client/index.html` says of the chart's tools, "the keys work while the chart has the
focus". The code binds them on the whole page outside the boxes, so a letter typed after a click
on the ship's view, the log or a button changes the chart's tool. This is the accident the owner
names.

## 2. Every key, and where it goes

| Key | Where | What it does today | Where it goes | Why |
|---|---|---|---|---|
| Tab | the order box | takes the suggestion | kept | the box's own, while typing |
| Escape | the order box | hides the suggestions | kept | the box's own |
| Enter | the order box | gives the order, or takes the chosen suggestion | kept | the box's own |
| ↑ and ↓ | the order box | move through the suggestions, or the orders given before | kept | the box's own |
| Enter | the harbour's door | says the line to the door | kept | the box's own |
| Escape | the page | puts down the chart's tool in hand (`seaMap.cancel`) | kept | never typed in an order (nudge 207's measure); it only undoes |
| r | the page | the chart's rose, the protractor | dropped as a key; its button stays | a letter typed in orders |
| l | the page | the chart's line | dropped as a key; its button stays | a letter typed in orders |
| o | the page | the chart's ring | dropped as a key; its button stays | a letter typed in orders |
| n | the page | the chart's note | dropped as a key; its button stays | a letter typed in orders |
| m | the page | the chart's list of marks | dropped as a key; its button stays | a letter typed in orders |
| `[` and `]` | the page | turn the view a point at a time, in both views | kept, in both views | the owner's exception (nudge 207): never used in orders, fine for turning the view in increments |
| `\` | the page | the view to her lee side again | kept, if the lead agrees | never typed in an order, so it meets nudge 207's measure. The owner named the brackets only, so it is put to the lead. The orbit's double-click does the same with the pointer |
| g | 1b (behind `?view=webgl`); the pilot | the WebGL view off and on | a tester's key behind `?view=webgl` until the default switches; then the view is a harbour setting, not a key | nudge 206 |
| u | the pilot | the light | a harbour setting | what is drawn |
| h | the pilot | the sun's shadows | a harbour setting | what is drawn |
| y | the pilot | her lanterns, in turn over the served ones | a harbour setting, her lanterns drawn as served; the turn's words stay a tester's switch (`&lanterns=`) | what is drawn; the words override the game, a tester's pose |
| f | the pilot | the guns' flashes as lights | a harbour setting | what is drawn |
| s | the pilot | the guns' smoke | a harbour setting | what is drawn |
| b | the pilot | the flags as cloth | a harbour setting | what is drawn |
| a | the pilot | the sails held by her masts | a harbour setting | what is drawn |
| e | the pilot | the ships in sight as themselves | a harbour setting | what is drawn |
| k | the pilot | the scene's stand-ins | dropped, with the stand-ins | the plan does not carry them (step 6) |
| c | the pilot | the coast | a harbour setting | what is drawn |
| v | the pilot | the seaway | a harbour setting | what is drawn |
| O (shift and o) | the pilot | the orbit, or the fixed view | a control on the page: the fixed view and back, if that stays a choice | what a player changes while looking |
| w | the pilot | the orbit held to the world, or turning with her | a control on the page: the orbit's lock | the owner's own example |
| none | the plan | the hull's two lights (nudge 205) | a tester's switch in the address; listed by nudge 206 among the harbour's settings, so the owner can play either | the owner chooses at the end, and the other light goes with its setting |

**The pilot's address switches stay for testers,** as they were: `?view=webgl`, `&light=1`,
`&shadow=1`, `&lanterns=`, `&sun=`, `&orbit=1` or `&orbit=world`, `&ships=1`, `&coast=1`,
`&flash=1`, `&smoke=1`, `&cloth=1`, `&aback=1`, `&sea=1`, `&picture=pilot`, `&pss=`,
`&pshadow=`, `&facing=`. To them the plan adds the hull's light (`&hull=smooth` for step 1's
smooth light; the pilot's flat light without it, nudge 205). `&scene=1` and `&sketch=` are not
carried (step 6). An address switch wins over the harbour's setting for that page.

## 3. What the departures bring

**To today's view: one small hash, to the lead first.**
- **The chart's five letters go;** their buttons stay. Their titles lose "(r)", "(l)", "(o)",
  "(n)" and "(m)", and the comment that names the keys goes.
- **The view's head keeps its words,** "[ and ] turn the view; \ returns to leeward" (`#ship-view`'s
  panel head in `client/index.html`). That is the page saying the keys that stay. If the lead
  drops `\`, the words lose it with the key.
- **Escape stays,** and the chart's own words may say it.
- **Its tests:** the letters r, l, o, n and m typed on the page outside the order box change
  nothing; the brackets turn the view; Escape puts the tool down.

**To the plan's steps:**
- **The pilot's keys for what is drawn are not carried as keys.** Each part's step carries its
  address switch, as section 4 of the plan says. The harbour's setting for it comes with the
  harbour's step, below.
- **The orbit's two controls come in step 3,** with the orbit: a lock ("turning with her" or
  "held to the world") and, if the fixed view stays a choice, "fixed" and "orbit". They sit on the
  view's panel head beside the words for the brackets, where the eye already is.
- **1b's g** stays a tester's key behind `?view=webgl` until the default switches.

**The harbour's visual settings: a step of their own, proposed after step 3.** The settings are
the player's file (`freesail/settings.py`: `DEFAULTS`, read and written by the harbour's form in
`client/harbour.html` and `client/harbour.js`). A `view` table would join it:
- the view (today's or the WebGL's, once the owner switches the default), the light, the
  shadows, her lanterns, the flashes, the smoke, the flags as cloth, the sails held, the ships in
  sight, the coast and the seaway;
- the hull's two lights, until the owner chooses;
- each part's setting on by default, as the owner played the pilot with every switch on; a part
  not yet built is read and ignored.

**The page reads them when it opens,** from the game's server, which the harbour starts. Which
route carries them is the step's to find, under the payload test: the settings name no place. The
files it would touch: `freesail/settings.py`, `client/harbour.html`, `client/harbour.js`, the game
server's route, `client/app.js`, and `tests/test_settings.py` with a browser test of the harbour's
form. It is not a hash of today's view, and the lead sizes it.

**Asked of the lead:**
1. the old view's hash (the chart's letters dropped; `\` kept or dropped);
2. the harbour's settings as a step of their own, and where it falls;
3. whether the fixed view stays a choice once the view opens in the orbit (the lead's ruling (B)).
