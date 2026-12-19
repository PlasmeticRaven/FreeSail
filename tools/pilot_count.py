"""The count against the pilot (package 135; the lead's nudge 203): the WebGL pilot's client
files against a step's, unit by unit, by body.

A unit is one top-level statement of the file's wrapper: a function, a `var` line (named by its
first name) or a shader's text, or an export. Bodies are compared with the comments and the
blank lines taken out and each line's spaces closed up, so a comment or an indent does not count
as a change.

Each of the pilot's units is one of:
- **as the pilot:** its body the same in the step; or, for a line of constants, every name on it
  in the step with the same value, on whatever line (a constant moved between lines is carried);
- **changed:** its name in the step, its body not the same (`--show NAME` prints the difference);
- **to come:** its name not in the step.

A unit of the step's whose name is not the pilot's is **the build's own**, except a line of
constants every name of which is the pilot's with the pilot's value (the pilot's constants
regrouped, counted under the pilot's lines).

Run from the repository's root, with the pilot's commit and the step's (a commit, or `.` for the
working tree):

    python3 tools/pilot_count.py 409042f .
    python3 tools/pilot_count.py 409042f 0a384ff6 --file client/app.js --list
    python3 tools/pilot_count.py 409042f . --show pressed

The pilot is on the branch `pkg-90-webgl-pilot` (fetch it first).
"""

from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys
from pathlib import Path

FILES = ("client/shipgl.js", "client/app.js")
# The page's units that moved to a file of their own and are counted as the page's still: the
# view's scene (package 135, step 9: `client/scene.js`, what the view draws besides her, the
# painter's picture's code too), its units the functions within its `make`.
MOVED = {"client/app.js": ("client/scene.js", "  function make(env) {")}
START = re.compile(r"^  (?:function\s+([\w$]+)\s*\(|var\s+([\w$]+)|(\S[^=(\s]*))")
CLOSING = re.compile(r"^  [}\])]")


def read(rev: str, path: str) -> str:
    """The file at a commit, or in the working tree for `.`."""
    if rev == ".":
        return Path(path).read_text(encoding="utf-8")
    return subprocess.run(
        ["git", "show", f"{rev}:{path}"], check=True, capture_output=True, text=True
    ).stdout


def moved_units(rev: str, path: str) -> dict[str, list[str]]:
    """The units of `path` that moved to a file of their own at `rev` (`MOVED`): the functions
    and lines within its maker, read as the page's top-level units; none where it has none."""
    if path not in MOVED:
        return {}
    where, maker = MOVED[path]
    try:
        text = read(rev, where)
    except (OSError, subprocess.CalledProcessError):
        return {}
    lines = text.split("\n")
    if maker not in lines:
        return {}
    start = lines.index(maker) + 1
    # the maker's body up to what it gives back, its own lines and constants beside it
    end = lines.index("    return {", start)
    body = [ln[2:] if ln.startswith("    ") else ln for ln in lines[start:end]]
    found = units("\n".join(body))
    found.update({k: v for k, v in units(text).items() if k not in found})
    return found


def code_of(line: str, in_block: bool) -> tuple[str, bool]:
    """The line with its comments taken out, and whether a block comment runs on past it."""
    out, i, quote = [], 0, ""
    while i < len(line):
        if in_block:
            end = line.find("*/", i)
            if end < 0:
                return "".join(out), True
            i, in_block = end + 2, False
            continue
        ch = line[i]
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < len(line):
                out.append(line[i + 1])
                i += 1
            elif ch == quote:
                quote = ""
        elif ch in "\"'`":
            quote = ch
            out.append(ch)
        elif line.startswith("//", i):
            break
        elif line.startswith("/*", i):
            in_block = True
            i += 1
        else:
            out.append(ch)
        i += 1
    return "".join(out), in_block


def units(text: str) -> dict[str, list[str]]:
    """The file's top-level units by name, each its body's lines, comments out, spaces closed."""
    found: dict[str, list[str]] = {}
    name, in_block = None, False
    for raw in text.split("\n"):
        code, in_block = code_of(raw, in_block)
        if not code.strip():
            continue
        m = START.match(code)
        if m and not CLOSING.match(code):
            name = m.group(1) or m.group(2) or m.group(3)
            if name.startswith(("'", '"')):
                name = code.strip().rstrip(";").strip("'\"")  # a directive, by its words
            while name in found:
                name += "#2"
            found[name] = []
        elif not code.startswith("   ") and not CLOSING.match(code):
            name = None  # outside the wrapper's body
        if name is not None:
            found[name].append(" ".join(code.split()))
    return found


def declarations(body: list[str]) -> dict[str, str] | None:
    """A one-line `var` unit's names and values; None for any other unit."""
    if len(body) != 1 or not body[0].startswith("var ") or not body[0].endswith(";"):
        return None
    text, parts, depth, cur = body[0][4:-1], [], 0, []
    for ch in text:
        depth += ch in "([{"
        depth -= ch in ")]}"
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    out = {}
    for part in parts:
        if "=" not in part:
            return None
        key, value = part.split("=", 1)
        out[key.strip()] = value.strip()
    return out


def constants(found: dict[str, list[str]]) -> dict[str, str]:
    every: dict[str, str] = {}
    for body in found.values():
        every.update(declarations(body) or {})
    return every


def count(pilot: dict[str, list[str]], step: dict[str, list[str]]) -> dict[str, list[str]]:
    """Each of the pilot's units and the step's own, by kind."""
    kinds: dict[str, list[str]] = {"as the pilot": [], "changed": [], "to come": [], "own": []}
    step_constants, pilot_constants = constants(step), constants(pilot)
    for name, body in pilot.items():
        decl = declarations(body)
        if step.get(name) == body:
            kinds["as the pilot"].append(name)
        elif decl and all(step_constants.get(k) == v for k, v in decl.items()):
            kinds["as the pilot"].append(name)
        elif name in step:
            kinds["changed"].append(name)
        else:
            kinds["to come"].append(name)
    for name, body in step.items():
        if name in pilot:
            continue
        decl = declarations(body)
        if decl and all(pilot_constants.get(k) == v for k, v in decl.items()):
            continue  # the pilot's constants regrouped
        kinds["own"].append(name)
    return kinds


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pilot", help="the pilot's commit")
    ap.add_argument("step", help="the step's commit, or . for the working tree")
    ap.add_argument("--file", action="append", choices=FILES, help="one file (default: both)")
    ap.add_argument("--list", action="store_true", help="name every unit of each kind")
    ap.add_argument("--show", metavar="NAME", help="the difference in one unit's body")
    args = ap.parse_args(argv)
    for path in args.file or FILES:
        pilot = units(read(args.pilot, path))
        step = units(read(args.step, path))
        step.update({k: v for k, v in moved_units(args.step, path).items() if k not in step})
        if args.show:
            if args.show in pilot or args.show in step:
                print(f"== {path}: {args.show}")
                diff = difflib.unified_diff(
                    pilot.get(args.show, []), step.get(args.show, []), "pilot", "step", lineterm=""
                )
                print("\n".join(diff) or "(the same)")
            continue
        kinds = count(pilot, step)
        print(f"== {path}: the pilot's {len(pilot)} units; the step's {len(step)}")
        for kind, names in kinds.items():
            print(f"{kind}: {len(names)}")
            if args.list and names:
                print("  " + ", ".join(names))
    return 0


if __name__ == "__main__":
    sys.exit(main())
