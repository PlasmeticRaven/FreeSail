"""Every place the game's code stores into a ship's `extra` (carried fault 142's guard).

    python tools/extra_stores.py          # the places with no row in the register
    python tools/extra_stores.py --all    # every place, as the scan finds it
    python tools/extra_stores.py --played "orders"   # the rows a census world's lines play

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
- the same through a name bound by a tuple (`ex, n = ship.extra, 1`) or a loop over
  extras (`for ex in (a.extra, b.extra)`), and in a function nested in the one that binds
  it;
- the same into a dict a function is handed under the name `extra` or `ex` (its
  parameter), wherever it was taken from, or under any name by a call in its own module
  that hands it an `extra` or a name bound to one (`_brace_up(ship, runner, st.extra)`);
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


def _bound(body: list[ast.AST], extra: object) -> set[str]:
    """The names a function binds to an `extra` in its own body (not in the functions
    nested in it): by assignment, a tuple's place, a walrus, a loop over extras; `extra`
    tells whether a name already known holds one (`ex2 = ex`)."""
    names: set[str] = set()

    def holds(v: ast.AST) -> bool:
        return _holds_extra(v) or (isinstance(v, ast.Name) and extra(v.id))  # type: ignore[operator]

    def pair(target: ast.AST, value: ast.AST) -> None:
        if isinstance(target, ast.Name) and holds(value):
            names.add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)) and isinstance(value, (ast.Tuple, ast.List)):
            for t, v in zip(target.elts, value.elts, strict=False):
                pair(t, v)

    for sub in body:
        if isinstance(sub, ast.Assign):
            for t in sub.targets:
                pair(t, sub.value)
        elif isinstance(sub, ast.AnnAssign) and sub.value is not None:
            pair(sub.target, sub.value)
        elif isinstance(sub, ast.NamedExpr):
            pair(sub.target, sub.value)
        elif isinstance(sub, (ast.For, ast.AsyncFor, ast.comprehension)):
            it = sub.iter
            if isinstance(it, (ast.Tuple, ast.List, ast.Set)) and any(holds(e) for e in it.elts):
                if isinstance(sub.target, ast.Name):
                    names.add(sub.target.id)
    return names


_BINDS = (ast.Assign, ast.AnnAssign, ast.NamedExpr, ast.For, ast.AsyncFor)


def _split(
    tree: ast.AST,
) -> tuple[list[ast.AST], dict[ast.AST, list[ast.AST]], dict[ast.AST, ast.AST]]:
    """In one walk: the module's functions, each before the functions nested in it; the
    nodes of each function's own body (not those of a function or class nested in it); and
    the function each nested function is nested in."""
    fns: list[ast.AST] = []
    body: dict[ast.AST, list[ast.AST]] = {}
    outer: dict[ast.AST, ast.AST] = {}
    todo: list[tuple[ast.AST, ast.AST | None]] = [(tree, None)]
    while todo:
        node, owner = todo.pop()
        for child in ast.iter_child_nodes(node):
            if owner is not None:
                body[owner].append(child)
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fns.append(child)
                body[child] = []
                if owner is not None:
                    outer[child] = owner
                todo.append((child, child))
            elif isinstance(child, (ast.ClassDef, ast.Lambda)):
                todo.append((child, None if isinstance(child, ast.ClassDef) else owner))
            else:
                todo.append((child, owner))
    return fns, body, outer


def _params(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    return [a.arg for a in [*fn.args.posonlyargs, *fn.args.args]]


def _aliases(tree: ast.AST) -> dict[ast.AST, set[str]]:
    """Each function's names for an `extra`, its enclosing functions' with them: bound in
    it, handed under `extra` or `ex`, or handed an `extra` by a call in the module, until
    no call hands one more."""
    fns, body, outer = _split(tree)
    by_name: dict[str, list[ast.AST]] = {}
    for fn in fns:
        by_name.setdefault(fn.name, []).append(fn)
    binds = {fn: [n for n in body[fn] if isinstance(n, (*_BINDS, ast.comprehension))] for fn in fns}
    calls = {fn: [n for n in body[fn] if isinstance(n, ast.Call)] for fn in fns}
    handed: dict[ast.AST, set[str]] = {
        fn: {a for a in [*_params(fn), *(a.arg for a in fn.args.kwonlyargs)] if a in HANDED}
        for fn in fns
    }
    known: dict[ast.AST, set[str]] = {}
    while True:
        for fn in fns:  # parents before the functions nested in them (`ast.walk`'s order)
            up = known.get(outer[fn], set()) if fn in outer else set()
            names = set(up) | handed[fn]
            while True:  # a name bound to a name already known (`ex2 = ex`)
                more = _bound(binds[fn], lambda n, names=names: n in names) - names
                if not more:
                    break
                names |= more
            known[fn] = names
        grown = False
        for fn in fns:
            for sub in calls[fn]:
                f = sub.func
                name = (
                    f.id
                    if isinstance(f, ast.Name)
                    else f.attr
                    if isinstance(f, ast.Attribute)
                    else ""
                )
                for callee in by_name.get(name, []):
                    params = _params(callee)
                    if params and params[0] in ("self", "cls") and isinstance(f, ast.Attribute):
                        params = params[1:]
                    given = list(zip(params, sub.args, strict=False))
                    given += [(kw.arg, kw.value) for kw in sub.keywords if kw.arg]
                    for param, value in given:
                        if _holds_extra(value) or (
                            isinstance(value, ast.Name) and value.id in known[fn]
                        ):
                            if param not in handed[callee]:
                                handed[callee].add(param)
                                grown = True
        if not grown:
            return known


class _Scan(ast.NodeVisitor):
    def __init__(self, module: str, known: dict[ast.AST, set[str]] | None = None) -> None:
        self.module = module
        self.known = known or {}
        self.stack: list[str] = []
        self.aliases: list[set[str]] = [set()]
        self.places: list[Place] = []

    # -- scopes ---------------------------------------------------------------------------

    def _function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        self.stack.append(node.name)
        self.aliases.append(self.known.get(node, set()))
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
        tree = ast.parse(text, str(path))
        s = _Scan(_module_name(path), _aliases(tree))
        s.visit(tree)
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


def played(name: str) -> set[tuple[str, str]]:
    """The rows whose store lines the census world `name` runs as it is made
    (`tools/checkpoint_names.job_world`): the register's claim that a world plays a row,
    shown by tracing the lines of the functions that hold a store (about four times the
    world's own time, so a survey, not a test)."""
    import threading

    import checkpoint_names as C

    lines: dict[tuple[str, str], dict[int, tuple[str, str]]] = {}
    for p in scan():
        path = str(ROOT / Path(*p.module.split(".")).with_suffix(".py"))
        fn = p.function.split(".")[-1] if p.function else "<module>"
        lines.setdefault((path, fn), {})[p.line] = p.row
    hit: set[tuple[str, str]] = set()

    def calls(frame, event, arg):  # noqa: ANN001, ANN202
        mine = lines.get((frame.f_code.co_filename, frame.f_code.co_name))
        if mine is None:
            return None

        def each(frame, event, arg):  # noqa: ANN001, ANN202
            if event == "line" and frame.f_lineno in mine:
                hit.add(mine[frame.f_lineno])
            return each

        return each

    job = next(j for j in C.jobs(C.RUN_S) if C.job_name(j) == name)
    sys.settrace(calls)
    threading.settrace(calls)
    try:
        C.job_world(job)
    finally:
        sys.settrace(None)
        threading.settrace(None)  # type: ignore[arg-type]
    return hit


def main(argv: list[str] | None = None) -> int:
    import argparse

    from freesail.core.extra_stores import REGISTER

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--all", action="store_true", help="every place, not only the new")
    ap.add_argument("--played", metavar="WORLD", help="the rows a census world's lines play")
    args = ap.parse_args(argv)
    if args.played:
        sys.path.insert(0, str(ROOT / "tools"))
        hit = played(args.played)
        for row, (holds, what) in sorted(REGISTER.items()):
            named = holds == "world" and what == args.played
            if named or row in hit:
                mark = "played" if row in hit else "NOT PLAYED"
                print(f"{row[0]} {row[1]}: {mark}{' (named here)' if named else ''}")
        return 0
    found = rows(scan())
    for row, places in found.items():
        if args.all or row not in REGISTER:
            lines = ", ".join(str(p.line) for p in places)
            print(f"{row[0]} {row[1]}: line {lines} ({places[0].function or 'module'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
