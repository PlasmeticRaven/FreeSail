import pathlib
def sub(path, old, new, n=1):
    p = pathlib.Path(path); t = p.read_text(encoding="utf-8")
    assert t.count(old) == n, (path, t.count(old), old[:60])
    p.write_text(t.replace(old, new), encoding="utf-8")
P="freesail/world/ports.py"
sub(P, "        (`chart.name_key`): the case", "        (`chart._name_key`): the case")
sub(P, "        key = name_key(words)\n", "        key = _name_key(words)\n")
sub(P, "import math\nfrom dataclasses import dataclass, field\n", "import math\nfrom dataclasses import dataclass, field\n")
sub(P, "from freesail.world import ordnance\n", "from freesail.world import ordnance\nfrom freesail.world.chart import _name_key\n")
sub(P, "from datetime import date, datetime, timedelta\nfrom pathlib import Path\n", "from datetime import date, datetime, timedelta\nfrom functools import lru_cache\nfrom pathlib import Path\n")
sub(P, "def port_files(root: Path = PORTS_DIR)", '''@lru_cache(maxsize=1024)
def _port_keys(port_id: str, name: str) -> tuple[str, ...]:
    """What a port is found by (`Ports.find`), as the chart matches a name: her id's words
    and her name, remembered, since an intent's reader asks it of every port in turn."""
    return tuple(k for k in (_name_key(port_id.replace("-", " ")), _name_key(name)) if k)


def port_files(root: Path = PORTS_DIR)''')

C="freesail/world/captains.py"
sub(C, '''def _place_id(world: Any, words: str) -> str:
    """A port's id,''', '''def port_words(port: Any, given: str = "") -> tuple[str, ...]:
    """What a port may be called in an intent the world writes for a captain, the name first
    and the id after it; the id alone where the port is not in this world's list."""
    names = (str(port.name), str(port.id)) if port is not None else (str(given),)
    return tuple(dict.fromkeys(n for n in names if n.strip()))


def first_read(
    world: Any, said: Iterable[str], destination: str, origin: str = ""
) -> tuple[str, str]:
    """The first of these words that a captain reads as an intent for `destination` (and from
    `origin`, where one is given), and "" after it; or "" and why the first of them was not.
    The world's own business writes a voyage in words from a port's name, and gives it to a
    captain in the tick, where words that no form reads, or a name the chart gives to
    another place, are no one's to answer and stopped the game (carried fault 341): it asks
    here first, and a voyage with no words is passed over with a line in her story."""
    why = ""
    for words in said:
        try:
            intent = read_intent(world, words)
        except ValueError as e:
            why = why or str(e)
            continue
        if intent.destination == destination and (not origin or intent.origin == origin):
            return words, ""
        why = why or f"'{words}' names another place to the chart"
    return "", why or "it has no name"


def _place_id(world: Any, words: str) -> str:
    """A port's id,''')
sub(C, '    "plain_position",\n', '    "first_read",\n    "plain_position",\n    "port_words",\n')

B="freesail/world/business.py"
sub(B, '''    either, nothing (she is gone from the sea as before). The sale and the purchase are
    kept on the business's record of her where she is one of its ships (`Drawn.landed`).
''', '''    either, nothing (she is gone from the sea as before). A route or a home whose port no
    captain finds by its name or its id is passed over for the next, before anything is
    bought for it, and said in her story (carried fault 341: it stopped the game). The sale
    and the purchase are kept on the business's record of her where she is one of its ships
    (`Drawn.landed`).
''')
sub(B, '''    # the return cargo: the best route worth carrying from this port, to her port of lading
    # first (the trade's own round), else to any port of the world
    least = float(data.get("price_ratio_least", 1.3))
    best: tuple[float, Any, str] | None = None
    origin = str(intent.origin or "")
''', '''    # the return cargo: the best route worth carrying from this port, to her port of lading
    # first (the trade's own round), else to any port of the world
    least = float(data.get("price_ratio_least", 1.3))
    routes: list[tuple[tuple[float, float], Any, str]] = []
    origin = str(intent.origin or "")
''')
sub(B, '''            key = (1.0 if b.id == origin else 0.0, pb / pa)
            if best is None or key > (1.0 if best[1].id == origin else 0.0, best[0]):
                best = (pb / pa, b, g)
    lines: list[str] = [sold] if sold else []
    if best is not None:
        _ratio, b, g = best
        carry = tons if tons > 0.0 else float(data.get("cargo_tons", [30, 120])[0])
        port.market.bought_from_port(g, carry)
        brain.set_intent(f"trade {carry:g} tons of {g} from {port.name} to {b.name}")
        lines.append(f"{carry:g} tons of {g} bought for {b.name}")
    elif origin and origin in ports.ports and origin != port.id:
        brain.set_intent(f"bound for {ports.ports[origin].name}")
        lines.append(f"sailing home to {ports.ports[origin].name} empty")
    else:
        business = getattr(world, "business", None)
        _note_landed(business, brain.vessel, "; ".join(lines))
        return False
''', '''            routes.append(((1.0 if b.id == origin else 0.0, pb / pa), b, g))
    lines: list[str] = [sold] if sold else []
    carry = tons if tons > 0.0 else float(data.get("cargo_tons", [30, 120])[0])
    words = ""
    passed: set[str] = set()
    # the best first, and of two alike the first come to
    for _key, b, g in sorted(routes, key=lambda r: r[0], reverse=True):
        if b.id in passed:
            continue
        words, why = first_read(
            world,
            [
                f"trade {carry:g} tons of {g} from {a} to {c}"
                for c in port_words(b)
                for a in port_words(port)
            ],
            b.id,
            port.id,
        )
        if words:
            port.market.bought_from_port(g, carry)
            lines.append(f"{carry:g} tons of {g} bought for {b.name}")
            break
        passed.add(b.id)
        lines.append(f"no voyage to {b.name}: {why}")
    if not words and origin and origin in ports.ports and origin != port.id:
        home = ports.ports[origin]
        words, why = first_read(world, [f"bound for {c}" for c in port_words(home)], home.id)
        lines.append(
            f"sailing home to {home.name} empty" if words else f"no voyage home to {home.name}: {why}"
        )
    if not words:
        _note_landed(getattr(world, "business", None), brain.vessel, "; ".join(lines))
        if passed or len(lines) > (1 if sold else 0):
            _tell(brain.vessel, world, lines)
        return False
    brain.set_intent(words)
''')
sub(B, '''    _note_landed(getattr(world, "business", None), brain.vessel, "; ".join(lines))
    story = list(getattr(brain.vessel, "story", ()) or ())
    story.append((int(world.clock.tick), "; ".join(lines)))
    brain.vessel.story = tuple(story[-20:])
    return True
''', '''    _note_landed(getattr(world, "business", None), brain.vessel, "; ".join(lines))
    _tell(brain.vessel, world, lines)
    return True


def _tell(vessel: Any, world: Any, lines: list[str]) -> None:
    """A line in a far ship's own story of what she did at her port."""
    story = list(getattr(vessel, "story", ()) or ())
    story.append((int(world.clock.tick), "; ".join(lines)))
    vessel.story = tuple(story[-20:])
''')
sub(B, '''    data = load_business()
    if not bool(data.get("transact", True)):
        return False
    intent = getattr(brain, "intent", None)
''', '''    from freesail.world.captains import first_read, port_words

    data = load_business()
    if not bool(data.get("transact", True)):
        return False
    intent = getattr(brain, "intent", None)
''')
