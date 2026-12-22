"""The one reader of the game's own data files (package 128, step 3; the lead's ruling of
2026-12-22 on the measure of what the tests' time goes to).

The cause it mends: every world on a chart read all 127 files of `data/ports/` again, and
every ship her file, through the YAML library's parser written in Python. In a sixth of the
fast tier two fifths of the processor's time was that parser, four fifths of it on those two
kinds of file; a new game and every loaded save pay the same. The library carries a parser
written in C that gives the same documents some seven times faster (`freesail/world/tide.py`
has read the chart's long manifest with it since milestone 5).

What `read_yaml` does, and what it will not:

- **A file of the game's own data** (its final path, resolved, inside `data/` or `client/`
  of the game's folder) is parsed by the C parser where the library has it. Every YAML file
  the repository holds there gives the same document under both parsers, with the same types
  and the same order of keys, and a test holds each one to it.
- **Where the C module is absent** the Python parser reads the file, as before: the game is
  slower there and no different.
- **A file the C parser refuses** is parsed again by the Python parser, so that what a person
  is told of a malformed file is to the letter what it was (the Python parser quotes the
  line and marks the place; the C parser does not), and a file only the Python parser takes
  is still taken.
- **Any other path** (a ship file in a temporary folder, a path a player names outside the
  game's folder) is parsed by the Python parser alone, as before. The two parsers do not
  agree on every malformed text: of 48,506 real data files with one to three characters
  spoiled at random, the Python parser refused 446 that the C parser took (a tab where no
  token can start; a `?` inside braces), the C parser refused 35 the Python one took, and
  one text gave two different documents. No file of the repository is among them, and a
  text from outside it never reaches the C parser by this function.
- **A text nested deeper than any data file is** (`TOO_DEEP`: brackets and braces opened
  one inside another, or a line's indent) goes to the Python parser, as before. The C
  library the downloads' locks pin (libyaml 0.2.5, in PyYAML 6.0.3) has no limit of its own
  and ends the whole process on a text nested some thousands deep, where the Python parser
  raises an error the game can tell; a later library refuses such a text itself. The game's
  own files nest three or four deep.
- **Nothing is kept.** No document is held between two calls or shared between two worlds,
  and a file edited between two readings is read again.

The Python parser is called as `yaml.safe_load`, by its name on the module at each call, so
that a test that puts its own reader there (tests/test_harbour.py) sees every call.

Only `freesail/ship/loader.py` and `freesail/world/ports.py` read through it in this hash;
the other loaders call the library themselves as they did, until the sweep after it.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

GAME = Path(__file__).resolve().parents[1]
# the folders whose files are the game's own, each compared resolved
OWN_FOLDERS = (GAME / "data", GAME / "client")


# Deeper than this, by brackets and braces or by a line's indent in spaces, a text is the
# Python parser's (the module's head says why). Judgement: thirty times what any file of
# the game has, and a twentieth of where the older C library first failed in the builder's
# reader's trial (2,000 deep on a thread's half-megabyte stack; 1,000 held on every stack
# tried).
TOO_DEEP = 100
_NOT_A_BRACKET = re.compile(r"[^\[\]{}]+")
_A_DEEP_INDENT = re.compile(rf"^ {{{TOO_DEEP * 2},}}\S", re.MULTILINE)


def is_too_deep(text: str) -> bool:
    """Whether `text` could nest deeper than `TOO_DEEP`: counted plainly, every bracket and
    brace as one that opens or closes whatever it stands in (a quoted one counts too, which
    can only send a harmless text to the slower parser), or a line indented past twice
    that many spaces."""
    if _A_DEEP_INDENT.search(text):
        return True
    depth = 0
    for mark in _NOT_A_BRACKET.sub("", text):
        if mark in "[{":
            depth += 1
            if depth > TOO_DEEP:
                return True
        elif depth:
            depth -= 1
    return False


def c_parser() -> Any | None:
    """The library's C parser, or None where its C module is not there."""
    return getattr(yaml, "CSafeLoader", None)


def is_the_games_own(path: str | Path) -> bool:
    """Whether `path`, resolved to its final place (a link followed), lies in the game's
    own `data/` or `client/`. A path no place can be made of is not."""
    try:
        final = Path(path).resolve()
        return any(final.is_relative_to(folder.resolve()) for folder in OWN_FOLDERS)
    except (OSError, ValueError, RuntimeError):  # RuntimeError: a link that leads to itself
        return False


def read_yaml(path: str | Path, text: str | None = None) -> Any:
    """The document of the YAML file at `path`; `text` is its text where the caller has read
    it already (and answered for a file that is not there in its own words). Raises what
    reading the file raises, and `yaml.YAMLError` in the Python parser's words."""
    if text is None:
        text = Path(path).read_text(encoding="utf-8")
    loader = c_parser() if is_the_games_own(path) else None
    if loader is not None and not is_too_deep(text):
        try:
            return yaml.load(text, Loader=loader)  # noqa: S506 - the safe loader, in C
        except Exception:  # noqa: BLE001, S110
            # Whatever the C parser raises (a refusal, or an error of another kind where the
            # Python parser has its own: a character it cannot encode), the text is parsed
            # again below, and is told in the Python parser's words or taken by it.
            pass
    return yaml.safe_load(text)
