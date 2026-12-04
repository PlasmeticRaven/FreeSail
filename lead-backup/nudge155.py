"""Nudge 155: a break from outside (opentelemetry-api 1.46.0); the cap is staged for the trunk.

Run from the repository's root: python3 -I nudge155.py
"""

import io

p = "docs/dev/M7-WorkPackages.md"
s = io.open(p, encoding="utf-8").read()
assert s.rstrip().endswith("is merged the other's side kept whole."), s[-200:]
note = (
    "\n\n**2026-12-04, 20:12 UTC (nudge 155): TO ALL THREE BUILDERS: A BREAK FROM OUTSIDE. YOUR BRANCH'S \"checks\" WILL GO RED ON ITS NEXT PUSH OF CODE, AND IT IS NOT YOURS. DO NOT RE-RUN IT, DO NOT MEND IT, AND DO NOT UPGRADE YOUR OWN MACHINE'S LIBRARIES.** opentelemetry-api 1.46.0 was published today at about 17:20 UTC; it makes the arguments of `get_logger` after the name keyword-only, and fastapi 0.165.1, the latest, passes them by position in its telemetry middleware. On any fresh install every request to the game's server raises \"TypeError: get_logger() takes 1 positional argument but 3 positional arguments (and 1 keyword-only argument) were given\": 198 tests of the fast tier fail on each system, every one a test that serves a page. Found by the test suite's builder (package 128's second step), verified by me from the red job's own log. Your own machines hold 1.45.x and are sound unless you install afresh: `pip show opentelemetry-api` says which; if you must reinstall, add `\"opentelemetry-api<1.46\"` to the command. The downloads are sound (their locks pin 1.45.2).\n\n"
    "**The mend is mine and is staged:** one line in `pyproject.toml`'s `server` extra, `\"opentelemetry-api<1.46\"`, on the trunk's tip, both cloud tiers running on it now. When it has joined the trunk I say so here; merge the trunk then (never a rebase) and your checks are green again. Until I say so: local runs stand as they are; a hash reported meanwhile is reported with its local tiers and with its \"checks\" red by this cause alone, the failed ids being tests that serve a page and the log showing 1.46.0 installed; say that in the report. **The tartane's builder:** if you are ready to report before the cap joins, report; I stage you on a trunk that holds it."
)
s = s.rstrip() + note + "\n"
io.open(p, "w", encoding="utf-8").write(s)

p = "docs/dev/ShipsNudge.md"
s = io.open(p, encoding="utf-8").read()
i = s.index("Latest note: ")
assert "Nudge number: 154." in s[i:]
io.open(p, "w", encoding="utf-8").write(
    s[:i]
    + "Latest note: 2026-12-04, 20:12 UTC (TO ALL THREE: a break from outside: opentelemetry-api 1.46.0, released today, breaks every request to the game's server on a fresh install; a branch's checks go red on its next push of code by this alone: do not re-run, do not mend, do not upgrade your own libraries; the cap is staged for the trunk and nudge 156 says when it has joined). Nudge number: 155.\n"
)
print("written")
