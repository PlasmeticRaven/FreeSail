# The scripts of VERDICT-24

Run from the root of a throwaway checkout, Python 3.11. `lines.py REF...`: the pytest lines the tool reads out of each version. `plants.py`: fourteen faults put into the tool and the workflow one at a time, and taken out again; whether the tests catch each.

The runs of the command itself were made in a clone under a made-up home folder, with a bare repository beside it for GitHub, the test files cut down to four and the packages this machine has not taken off the list. Branches with one planted test file each: `os._exit(3)` in a test (a dead process); a test that leaves a child running; two tests that sleep (for Ctrl+C); twelve failing tests with the home folder and the user's name in their ids and messages.
