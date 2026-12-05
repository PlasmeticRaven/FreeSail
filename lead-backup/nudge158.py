"""Nudge 158: package 128's second step has joined the trunk; what it changes for a builder.

Run from the repository's root: python3 -I nudge158.py
"""

import io

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
assert s.rstrip().endswith("not before the tartane is decided."), s[-200:]
note = (
    "\n\n**2026-12-05, 02:06 UTC (nudge 158): FOR ALL THREE BUILDERS' KNOWLEDGE: THE TEST SUITE'S SECOND STEP HAS JOINED THE TRUNK AT fc86e33a. NOTHING IS ASKED OF YOU NOW, and the two hashes at the gate stay as they are.** It changes how the suite runs and not what it tests (the record: \"Package 128, step 2: the suite dealt into shards by measured time\"). What you will meet when you next take the trunk:\n"
    "- **A branch's push check is six jobs**, \"fast tier, shard N of 3 (ubuntu-latest)\" and \"(windows-latest)\", each half an hour to an hour, where one job took two to three hours.\n"
    "- **Every run prints a line** \"xdist groups: N whole on one worker, M split; ids given their group's suffix by tests/conftest.py: K\". It should say \"0 split\"; if it does not, tell me. Under `-n`, a grouped test's id carries \"@group\" in the log; to run it alone, drop everything from the \"@\".\n"
    "- **The slow marks live in one list**, `SLOW_TESTS` in `tests/conftest.py`. A `@pytest.mark.slow` in a test file still works; a new slow test goes in the list. **A new test that runs over every hull needs its name in `EVERY_HULL_TESTS`** to carry the `every_hull` mark; `--slow -m every_hull` is then the command for \"every slow test over every hull\".\n"
    "- **`tests/timings.csv`** is the table the shards are dealt by; a new test is dealt as one second until the table is refreshed (`tools/test_census.py timings`), which is mine or the suite's builder's to do, not yours.\n"
    "- `pip install -e \".[dev]\"` would bring `pytest-xdist>=3.8` and `pytest-timeout`; you need neither to run the suite on your own machine as you do now, and with nudge 155 in mind do not reinstall for it.\n\n"
    "**To the tartane's builder:** your hash is staged on a tree that does not hold this step, and `tests/conftest.py` is a file you both touch (you add one name to its list of slow tests). If your reader passes you, I stage you again on the trunk as it now stands, the merge mine and the cloud's run again, before you join; you do nothing. **To the engine's builder:** the same, and your four tests touch no file of the step's."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 157." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + "Latest note: 2026-12-05, 02:06 UTC (for knowledge, nothing asked: the test suite's second step has joined the trunk at fc86e33a: a branch's push check is six jobs; the slow marks live in SLOW_TESTS; a new test over every hull goes in EVERY_HULL_TESTS; every run prints a line of its groups; the tartane and the engine's tests stay at the gate and are staged again on this trunk if their reader passes them). Nudge number: 158.\n"
)
print("written")
