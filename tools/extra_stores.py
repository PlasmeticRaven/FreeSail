"""Every place the game's code stores into a ship's `extra` (carried fault 142's guard).

    python tools/extra_stores.py          # the places with no row in the register
    python tools/extra_stores.py --all    # every place, as the scan finds it

A ship's `extra` (`ship.graph.Ship.extra`) is the store every system keeps its state in,
and a checkpoint (`freesail/core/replay.py`) is a pickle of the World with every ship's
`extra` in it. A new kind of thing put there and never met by the checkpoint's census
breaks every later checkpoint of a game that makes one, in silence: the store of shot
plugs (carried fault 123) and the fight on deck (142) each did. The register
(`freesail/core/extra_stores.py`) names every place that stores into an `extra` and the
census world that plays it; this scan finds the places, so that a new one with no row
fails `tests/test_extra_stores.py` at once.

The scan reads the syntax of every module under `freesail/` and finds a store by these
forms:
- `X.extra[key] = v` (and `+=`, an annotated assignment), and `getattr(X, "extra")[key]`;
- `X.extra.setdefault(key, ...)`, `X.extra.update({...})`, `X.extra.__setitem__(...)`;
- the same through a name the function binds to an `extra` (`ex = ship.extra`, `ex =
  ship.extra or {}`, `ex = getattr(ship, "extra", None)`);
- the same into a dict a function is handed under the name `extra` or `ex` (its
  parameter), wherever it was taken from;
- the whole `extra` given (`X.extra = {...}`, `X.extra |= {...}`).

A key is said as the code writes it: a string by its words, a name (a module's constant)
by its name. A store is one row per module and key, however many lines write it.
"""

from __future__ import annotations

import ast
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PACKAGE = ROOT / "freesail"
HANDED = ("extra", "ex")  # the names a function is handed an `extra` under
WHOLE = "<the whole extra>"  # the key of a store that gives a ship's `extra` whole
WRITES = ("setdefault", "update", "__setitem__")


@dataclass(frozen=True)
class Place:
    """One line that stores into an `extra`."""

    module: str  # "freesail.combat.boarding"
    line: int
    function: str  # the function's qualified name, "" at a module's top
    key: str  # the key as the code writes it: "'fight'", or a constant's name, "RIG_KEY"
    form: str  # "item", "setdefault", "update", ...

    @property
    def row(self) -> tuple[str, str]:
        return (self.module, self.key)


def _module_name(path: Path) -> str:
    rel = path.relative_to(ROOT).with_suffix("")
    return ".".join(rel.parts)


def _is_extra(node: ast.AST) -> bool:
    """`X.extra`, or `getattr(X, "extra", ...)`."""
    if isinstance(node, ast.Attribute) and node.attr == "extra":
        return True
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "getattr"
        and len(node.args) >= 2
        and isinstance(node.args[1], ast.Constant)
        and node.args[1].value == "extra"
    )


def _holds_extra(node: ast.AST) -> bool:
    """A value a name may be bound to that is an `extra`: itself, or one side of an `or`
    or a conditional (`ship.extra or {}`, `ship.extra if ship else {}`)."""
    if _is_extra(node):
        return True
    if isinstance(node, ast.BoolOp):
        return any(_holds_extra(v) for v in node.values)
    if isinstance(node, ast.IfExp):
        return _holds_extra(node.body) or _holds_extra(node.orelse)
    return False


def _key(node: ast.AST) -> str:
    if isinstance(node, ast.Constant):
        return repr(node.value)
    if isinstance(node, (ast.Name, ast.Attribute)):
        return ast.unparse(node)
    return f"<{ast.unparse(node)}>"


class _Scan(ast.NodeVisitor):
    def __init__(self, module: str) -> None:
        self.module = module
        self.stack: list[str] = []
        self.aliases: list[set[str]] = [set()]
        self.places: list[Place] = []

    # -- scopes ---------------------------------------------------------------------------

    def _function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        self.stack.append(node.name)
        names = {
            a.arg
            for a in [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
            if a.arg in HANDED
        }
        for sub in ast.walk(node):
            if isinstance(sub, ast.Assign) and _holds_extra(sub.value):
                names |= {t.id for t in sub.targets if isinstance(t, ast.Name)}
            if isinstance(sub, ast.AnnAssign) and sub.value is not None:
                if _holds_extra(sub.value) and isinstance(sub.target, ast.Name):
                    names.add(sub.target.id)
            if isinstance(sub, ast.NamedExpr) and _holds_extra(sub.value):
                names.add(sub.target.id)
        self.aliases.append(names)
        self.generic_visit(node)
        self.aliases.pop()
        self.stack.pop()

    visit_FunctionDef = _function
    visit_AsyncFunctionDef = _function

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.stack.append(node.name)
        self.generic_visit(node)
        self.stack.pop()

    # -- stores ---------------------------------------------------------------------------

    def _target(self, node: ast.AST) -> bool:
        """Whether `node` is an `extra`: itself, or a name this function binds to one."""
        if _is_extra(node):
            return True
        return isinstance(node, ast.Name) and node.id in self.aliases[-1]

    def _add(self, line: int, key: str, form: str) -> None:
        self.places.append(Place(self.module, line, ".".join(self.stack), key, form))

    def _assigned(self, targets: list[ast.AST], line: int, form: str) -> None:
        for t in targets:
            for sub in ast.walk(t) if isinstance(t, (ast.Tuple, ast.List)) else [t]:
                if isinstance(sub, ast.Subscript) and self._target(sub.value):
                    self._add(line, _key(sub.slice), form)
                elif _is_extra(sub):
                    # the whole `extra` given (`ship.extra = {...}`, `ship.extra |= {...}`)
                    self._add(line, WHOLE, form)

    def visit_Assign(self, node: ast.Assign) -> None:
        self._assigned(list(node.targets), node.lineno, "item")
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        self._assigned([node.target], node.lineno, "item")
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None:
            self._assigned([node.target], node.lineno, "item")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        f = node.func
        if isinstance(f, ast.Attribute) and f.attr in WRITES and self._target(f.value):
            if f.attr == "update":
                keys: list[str] = []
                for a in node.args:
                    if isinstance(a, ast.Dict):
                        keys += [_key(k) if k is not None else "<**>" for k in a.keys]
                    else:
                        keys.append(f"<{ast.unparse(a)}>")
                keys += [repr(kw.arg) if kw.arg else "<**>" for kw in node.keywords]
                for k in keys:
                    self._add(node.lineno, k, "update")
            else:
                self._add(node.lineno, _key(node.args[0]) if node.args else "<?>", f.attr)
        self.generic_visit(node)


def scan(root: Path = PACKAGE) -> list[Place]:
    """Every place under `root` that stores into an `extra`, in the order of the files and
    their lines."""
    import re

    # a store of every form names `extra`, or a dict handed under `ex`: a module with
    # neither word is not parsed (a quarter of the package's text)
    words = re.compile(r"extra|\bex\b")
    out: list[Place] = []
    for path in sorted(root.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        if not words.search(text):
            continue
        s = _Scan(_module_name(path))
        s.visit(ast.parse(text, str(path)))
        out += sorted(s.places, key=lambda p: p.line)
    return out


def rows(places: list[Place]) -> dict[tuple[str, str], list[Place]]:
    """The places by their row (module and key)."""
    out: dict[tuple[str, str], list[Place]] = {}
    for p in places:
        out.setdefault(p.row, []).append(p)
    return out


def key_value(module: str, key: str) -> str | None:
    """The key a row's store writes, as the game holds it in an `extra`: a string as
    written, a constant's value by its name in its module; None for a key made at run
    time."""
    if key.startswith("<"):
        return None
    import importlib

    try:
        value = ast.literal_eval(key)
    except (ValueError, SyntaxError):
        value = _named(importlib.import_module(module), key)
        if value is None:
            # a constant imported inside the function that stores it
            path = ROOT / Path(*module.split(".")).with_suffix(".py")
            head = key.split(".")[0]
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    for alias in node.names:
                        if (alias.asname or alias.name) == head:
                            source = importlib.import_module(node.module)
                            rest = key.split(".")[1:]
                            value = _named(source, ".".join([alias.name, *rest]))
    return value if isinstance(value, str) else None


def _named(value: object, dotted: str) -> object:
    for part in dotted.split("."):
        value = getattr(value, part, None)
        if value is None:
            return None
    return value


def main(argv: list[str] | None = None) -> int:
    import argparse

    from freesail.core.extra_stores import REGISTER

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--all", action="store_true", help="every place, not only the new")
    args = ap.parse_args(argv)
    found = rows(scan())
    for row, places in found.items():
        if args.all or row not in REGISTER:
            lines = ", ".join(str(p.line) for p in places)
            print(f"{row[0]} {row[1]}: line {lines} ({places[0].function or 'module'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
