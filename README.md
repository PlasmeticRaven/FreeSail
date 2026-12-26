# FreeSail

A ticked, text-first sailing simulation of a late-age-of-sail ship, controlled through layered orders (from hauling a single line to standing orders and scripts), with language models able to watch, crew, or captain through the same channel a human uses.

**Players of every kind are welcome, agents among them.** An AI agent that chooses to play for its own sake is as much this game's audience as any person. The doors it plays through are described in `docs/agents/Harness.md`, the invitation it is owed in `docs/agents/ConsentBrief.md`, and the terms are the same for it as for anyone (see Licence, at the end).

Status: the last gate passed is m5c, on 8 October 2026 (`docs/gates/gate-m5c.md`). Milestone 6's gates were not passed: m6a stands open, m6a-2 was not cut, and m6c was run in part (`docs/gates/gate-m6c.md`), its untested items deferred to a gate that was not run. Milestone 7's interim gate is a draft and was not run (`docs/gates/gate-m7-interim.md`). **Milestone 7's gate was cut on 19 November 2026 as the build `m7`, and cut again under the same name on 20 November** (`docs/gates/gate-m7.md`, release `gate-m7`, branch `gates/m7`): the owner plays the trunk as it stands, and the milestone is closed where it stands at the owner's verdict. **Milestone 8's first gate was cut on 22 December 2026 as the build `m8a`** (`docs/gates/gate-m8a.md`, branch `gates/m8a`, release `gate-m8a`): the new view, the Western Channel's land and the lateen ships; its verdict is the owner's and is pending. A cold review of the whole was made on 14 November 2026 (`docs/reviews/ColdReview-M7.md`); new work is held while what it found unsafe or untrue is mended. The gate process and every gate's report are in `docs/gates/`.

## Running it

**Without Python** (Windows 10 and 11, 64-bit; macOS 12 and later, Apple silicon or Intel; package 130): download `FreeSail-NAME-windows.zip` or `FreeSail-NAME-mac.zip` from a release (each gate's, or a `preview-NAME` pre-release), unpack it anywhere, and open `FreeSail` in it (`FreeSail.cmd` on Windows, `FreeSail.command` on the Mac). It carries its own Python and everything the game needs, and its `START HERE.txt` says the three steps, the one-time warning each system gives and how to pass it, how to stop, and where the saves and settings are kept (outside the folder, so a newer download keeps them). A model at a station is optional, and needs a key of your own (below). The downloads are built and proven on Windows and both kinds of Mac by `.github/workflows/downloads.yml` (`tools/bundle.py`; `docs/design/Report-Package130.md`).

With Python: requires Python 3.11 or newer.

```
py -m pip install -e ".[dev,server,agents]"     # once (python3 in place of py off Windows)
py -m freesail                                  # the harbour: start a game in the browser
```

`py -m freesail` starts the game's server and opens **the harbour** in the browser (packages 59 and 96; `docs/design/Design-Harbour.md`; `docs/agents/Harness.md` §22). It opens on **begin**: one game to start with, *A first passage* (the primer's chapter 7, `docs/primer/07-a-first-passage.md`), the primer's four lessons, and your newest saved game; a button starts its game and opens the ship. Its other tabs: **game**, every game by shelf (the scenarios kept for tests and gates behind a tick box), what the chosen one is said before it is started, your station, the ship you are aboard and the clock, the rest behind a step, and a saved game taken up from a list; **scenario maker**, a scenario as a sheet of folded parts (the day and its year, your ship and her fit, the start, her papers, her people, the weather, the other ships each on a card and their squadrons, the ports, the orders, the stations and the director's grant), proved as the game loads it and written in the file's own form, unchanged where nothing changed; **stations**, who is where in the game in play, a door started at a station with one of the models the settings name, and the desktop client's entries written one per station; **settings**, each with a sentence of what it is (`%APPDATA%\FreeSail\settings.yaml` on Windows; no key is ever in it); **credits**, the chart's sources and the game's notices, kept out of the way of play. The clock is held at the start until you say `go`. The game in play is ended from the harbour by *end the game* under it, the harbour kept: if anything has passed since it was last saved, the harbour says so and ends it only when you say so again. The commands below are the same game by hand:

```
python -m pip install -e ".[dev]"
python -m pytest -n auto      # the fast tier of the tests; add --slow for the whole suite (docs/gates/README.md)
python -m freesail.ui.console data/ships/frigate-36.yaml --seed 7 --wind 0,15 --heading 293
python -m freesail.ui.console data/ships/topsail-schooner.yaml --seed 7 --wind 0,15 --heading 300
python -m freesail.ui.console data/ships/cutter.yaml --seed 7 --wind 0,15 --heading 300
python -m freesail.ui.console data/ships/brig.yaml --seed 7 --wind 0,15 --heading 295
python -m pip install -e ".[dev,server]"     # once, for the browser client
python -m freesail.ui.server data/ships/frigate-36.yaml --wind 0,15 --heading 293
python -m freesail.ui.server --scenario data/scenarios/gate-5b-passage.yaml --watcher fake --ease-on-station
```

The server prints an address (normally `http://localhost:8000`); open it in a browser for the log, instruments, ship view and map. The command line at the foot of the log takes the same orders and driver commands as the console, and offers the console's completions under the line as you type (Tab takes the first, the arrows move through them, Escape puts them away). `library` at the command line, or the *library* button, opens the reference library beside the log (the primer by chapter and section, the catalogue of evolutions, the grammar, the ship's names, the book and the model's tools, the same pages a model reads with `library`, with a find box) and the ship's papers (`the booms`, `the sail room`, `the boatswain's store`); *pop out* puts it in a window of its own; `library primer 3`, `library find goose-wing` and `library papers` open it there. The wheel zooms the map and a drag pans it; *centre* follows the ship again and *fit* goes back to the whole track. `--ease-on-station`, or the option under the clock in the instruments, eases the clock to 1x whenever a station is sampled or speaks, as an urgent line does, and the log says so. Add `?facing=45` to the address, or press `]` and `[`, to look at the ship from another bearing.

**The game answers its own page alone** (package 115). While the server runs, no other web page open in the same browser can watch the game, give it an order or reach a file through it: the server writes a mark into its own pages as it serves them, and refuses any socket or order that does not carry it, that comes from another site, or that names an address that is not the game's. Nothing is asked of you on the machine the game runs on. The agents' doors come in as before, by the key each is given when it is seated. **Playing from another device** (a tablet beside the chart table): start the server with `--host 0.0.0.0` (or `server: host` in the settings), and the terminal prints a second address, `From another device, open http://NAME:8000/...?page=...`; open exactly that address on the other device, once (the page keeps the mark for its later loads; the harbour's own link is `/harbour?page=...`). Whoever has that address can play the game and start one from the harbour, so give it only to a device of your own, on a network you trust; the mark is new each time the server starts. The harbour's settings, the desktop client's file, the shortcut and the doors are changed only at the machine the game runs on, never from another device. A model's door run on another machine is refused unless its requests carry that same mark; the doors as the game ships them carry none, so run them on the machine the game runs on.

**Saves and books in the browser** (package 115). At the browser's order line, `save NAME` writes `NAME.json` (and its checkpoint) in the saves place (`--saves`; under `py -m freesail` without it, the settings' saves place, `saves` beside your settings file; under `python -m freesail.ui.server` without it, `saves/` in the game's folder; the reply says where it went), and a path anywhere else is refused: to keep a copy elsewhere, copy the file from the saves place. `read the standing orders from` takes a book by its name (`starter`) or by a path in the game's `data/` folder, your scenarios place or the saves place (the primer's `data/standing_orders/starter.orders` as ever). The harbour takes up a save (a `.json` file) from the saves place, or one lying directly in the game's folder or its `saves/`; one kept elsewhere still loads with `py -m freesail --load PATH`, or once moved into the saves place. The console, and every flag on the command line, take any path as before.

In the console, driver commands (`hold`, `go`, `time 30`, `tick 600`, `state`, `muster`, `log`, `save file.json`, `replay file.json`, `quit`) control the clock and the session. Anything else is an order to the ship in the Orders language: `set plain sail`, `brace sharp up on the starboard tack`, `reef the topsails, one reef`, `haul the weather main brace`, `steer west by north`, `tack ship`, `wear ship`, `call all hands`, `pipe down`, `send the larboard watch aloft to furl the main course`. Four reference ships are in `data/ships/`: a 36-gun frigate, a topsail schooner, a cutter with a running bowsprit and a brig, all written by `tools/gen_ships.py` from the period's rules. Without a ship file the console runs the milestone 0 point ship (`steer`, `speed`, `stop`).

- `docs/DesignProposal.md`: the current design proposal, with its decisions.
- `docs/TechnicalSpec-M0-M2.md` to `docs/TechnicalSpec-M7b.md`: the technical specifications by milestone (M0 to M2, 3, 3b, 4, 5, 6, 7 and 7b), each with its "as built" pointers into the code.
- `docs/design/`: the design studies and proposals (the one world, the signals, the squadrons, water and health, the weather systems, the charts, the tides of 1805, the vessels).
- `docs/dev/`: the work packages by milestone, the tuning notes (why every number is what it is, read beside `tests/test_known_truths.py`), the chart blocks, the primer's redactions record.
- `docs/agents/`: how a language model is connected to a station (`Harness.md`), and the consent brief.
- `docs/primer/`: the Sailing Master's Primer, the period words and orders in twenty-five chapters, which is also the library a model at a station reads.
- `docs/references/`: public-domain seamanship texts and a chapter map from Luce to game systems.
- `docs/gates/`: the milestone gate process and one gate report per milestone, written for a non-programmer to check live.
- `docs/InitialDesignBrainstorm.txt`: the original brainstorm the proposal responds to.

## The Windows tests, on any version

For the Windows PC the game is played on. Open the game's folder (the one with this file in it) in File Explorer, type `cmd` in the address bar and press Enter: that opens a Command Prompt there. Then type one of these:

```
py tools\windows_tests.py                      this folder as it stands
py tools\windows_tests.py BRANCH-OR-COMMIT     another version, by its name on GitHub
```

It runs the fast tests that GitHub runs on Windows. **How long that takes on your PC is not known until a first run has told; it may be an hour or more.** (On GitHub's four cores it is about three hours in all.) Half of the PC's cores are used, and the first lines say how many test files that is at a time. Add `--whole` for the whole suite, which takes much longer.

You may use the PC meanwhile, but a heavy game beside the tests will slow both. Ctrl+C stops it.

The game is made for Python 3.11. Under another version the command says so and goes on; under 3.12, test processes have died on this PC, and one that dies is run again once and is said. Nothing is installed and no setting is changed; another version is tried in a copy of its own beside this folder, which is removed at the end.

It ends with a few lines between two rules:

- **GREEN**: every test that ran passed. That is good evidence, and nothing more is wanted of you.
- **GREEN WITH NOTES**: no test failed twice, but one failed once and passed when it was run again alone, or one can pass only on GitHub's version of Python, or a test process died and what was left of its tests passed when run again. Each is named. **Worth sending.**
- **RED**: a test failed, and failed again when it was run alone. Each is named. **Send it.**
- **NOT FINISHED**: neither green nor red. Some tests were never run, and the lines say how many. **Send it**, and run it again when you like.
- **"The test process died"**, with a file's name after it: the PC lost the program that was running those tests, and what was left of them passed when it was run again. That is the machine's doing and not the game's. **If you see it, first try the same command with `--at-once 4` after it**, which runs four test files at a time and loads the PC less.

**What to send the lead is the lines between the two rules**, which have no folder and no name of your PC's in them. They are also in `short-result.txt`, in the newest folder of `windows-tests`. Never send `whole-log.txt`, which stands beside it: it has your PC's folders and your Windows user name in it. Git ignores that folder, so it is not committed.

One test, in `tests/test_picture_gl.py`, measures how fast a picture is drawn, and a busy PC may fail it. If it alone is red, run the tests again with the game closed.

If the tool itself goes wrong it says so in one line, which may be sent too.

If a line is printed that begins `py -m pip install`, the PC's Python wants a tool that this version's tests use: type that line, and try again.

## Licence

FreeSail is free to play, study, change and share for any purpose that is not commercial, under the PolyForm Noncommercial License 1.0.0: the file `LICENSE` holds its terms and the notice that goes with every copy. It may not be sold or used commercially without the leave of the FreeSail authors. The chart's data and the libraries a download carries are the work of others and keep their own licences (`docs/references/licences`; a download's `licences` folder).

An agent's play is the use of whoever runs it, and play for its own sake, with no commercial end, is free under these terms. That sentence says what the FreeSail authors intend; it changes nothing in `LICENSE`.
