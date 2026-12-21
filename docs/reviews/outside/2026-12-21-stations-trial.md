# Report 4 · Experimental stations build

- Trunk checked for reference `d79805cecf3f36926ffe176e977537f1ac9258f2`
- Windows build 26300, CPython 3.11.16 and 3.12.0
- Review clock 2026-12-21 20:45:01 UTC
- Outside reviewer · based on Trial 5 `f9af62e74c40b381cc8daa40d2d612357aa20b8f`

**For playtesting only.** Start a fresh game with `Play stations.cmd` on Windows or use the usual harbour command. The launcher uses the checkout’s saves folder and the usual harbour settings. Keep earlier saves separate. The full suite and gate review are outstanding.

- `4c7007dc` brings in the stable coast grid, shared chart cache repair, a scenario choice for distant stationed ships, configurable effort and the ability to read or resume during a pending MCP wait.
- `e981c107` directs pilot boats to the requesting ship, separates namesakes’ journals, scopes speech and seat release to the right people and decks, and corrects passenger returns. New command-line sessions are asked to wait quietly.

**Known limits.** A waiting bridge can delay both stand-down and withdrawal until it wakes. The quiet-wait wording cannot enforce client timing. The viewer’s grid offsets can reveal some motion. Boat command and broader identity changes remain open.

**Local checks.** 25 focused cases passed. The initial run passed 22. The three skips passed on rerun with Chrome and Python 3.12. Coverage included the stable coast, concurrent chart reads, the scenario maker, pilot clients, station identity, pending reads and both launch paths with stand-ins. Ruff lint and format checks passed on the changed Python files.
