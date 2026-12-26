# The scripts of VERDICT-25

Run from the root of a throwaway checkout. `plants.py`: eighteen faults put into `tools/windows_tests.py` one at a time, and taken out again; whether its tests catch each. `names.py`: made-up names through the scrubber. `some_files.py LIST [the tool's own words]`: the tool itself, on the test files named in LIST alone.

The planted versions had one test file each in a cut-down tree, with a counter that wrote a mark at every run of every test: a process that dies once, and one that dies twice; a test that fails once, and one that fails twice; a file dealt in 23 parts, one of which dies as it is loaded; a process that dies and then a test that fails; `pytest.exit` in the middle of a file.
