"""The named slots of a line, filled by plain replacement (carried fault 204, its second reader).

A line that has been in a saved game (an evolution's, a script's, a captain's book's) may come
from anybody's checkpoint. Given to the language's own formatting, `{ship.name}` in it is an
attribute read, and a walk of them reaches whatever the program holds. Here a slot is a name in
braces and nothing else: it is filled with its value, and any other braces are left as written.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

SLOT = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


def slots(line: str) -> set[str]:
    """The names of a line's slots."""
    return set(SLOT.findall(line))


def fill(line: str, values: Mapping[str, Any]) -> str:
    """The line with each slot that has a value filled, once: what a value itself holds is
    never read for slots. A slot without one is left as written."""
    return SLOT.sub(lambda m: f"{values[m[1]]}" if m[1] in values else m[0], str(line))
