"""A pin that is one system's, held for that system (package 128, step 3).

A long day's later hours are each machine's own: Windows' mathematics library answers
`sin` and `cos` differently from Linux's in the last place, her state differs from the
first ticks, and by the thirtieth hour a ship can anchor a minute later or log a score of
lines more (carried fault 77; the step's probe sailed ten pinned days on each system,
docs/dev/census/step3/long-days-by-system.csv). Since the tide's amplitude is made by
`math.hypot` (carried fault 74) the Linux systems are one, on every day sailed on two of
them; so the systems that part are Linux and Windows, and no version of a library is
named here.

Two rules, the lead's of 10 December:

- **A digest of a day is the reference system's, Linux's**, asserted there exactly and
  not elsewhere (`digest_as_pinned`). A digest holds every word and count of every line
  and every float to nine significant digits (`LogBook.digest`, freesail/core/events.py),
  not every float whole: floats that part beyond the ninth digit give one digest (the
  lead's reader, 2026-12-18: the station in a gale sailed on two trees, 301 floats
  differing by 4.7e-13 at most, one digest). Where the systems part within nine digits,
  or in a word or a count, the digest differs and does not say in which.
- **A count or a tick that differs is pinned for each system**, each figure written
  beside the other, measured (`as_pinned`); a system that is neither is held to the span
  of the known figures and no wider.

Nothing here loosens a pin on a system that had one: Linux asserts what it asserted.
"""

from __future__ import annotations

import sys
from typing import Any

ON_LINUX = sys.platform.startswith("linux")
ON_WINDOWS = sys.platform.startswith("win")


def _within(got: Any, a: Any, b: Any) -> bool:
    """`got` within the span of two pinned figures: a number between them, a text equal to
    both, a list or a tuple of the same length within them place by place."""
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return got == a or got == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return isinstance(got, (int, float)) and min(a, b) <= got <= max(a, b)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return (
            isinstance(got, (list, tuple))
            and len(got) == len(a) == len(b)
            and all(_within(g, x, y) for g, x, y in zip(got, a, b, strict=True))
        )
    return got == a == b


def as_pinned(got: Any, *, linux: Any, windows: Any) -> bool:
    """Whether `got` is the figure pinned for the system the test runs on: Linux's on
    Linux, Windows' on Windows, each exactly; on another system, within the span of the
    two."""
    if ON_LINUX:
        return got == linux
    if ON_WINDOWS:
        return got == windows
    return _within(got, linux, windows)


def digest_as_pinned(got: str, linux: str) -> bool:
    """Whether a day's digest is the one pinned: Linux's, asserted on Linux; on another
    system it is not judged (the states, the ticks and the counts beside it are)."""
    return got == linux if ON_LINUX else True
