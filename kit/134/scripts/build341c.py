import pathlib
def sub(path, old, new, n=1):
    p = pathlib.Path(path); t = p.read_text(encoding="utf-8")
    assert t.count(old) == n, (path, t.count(old), old[:60])
    p.write_text(t.replace(old, new), encoding="utf-8")
C="freesail/world/captains.py"
sub(C, '''    world: Any, said: Iterable[str], destination: str, origin: str = ""
) -> tuple[str, str]:
    """The first of these words that a captain reads as an intent for `destination` (and from
    `origin`, where one is given), and "" after it; or "" and why the first of them was not.
''', '''    world: Any, said: Iterable[str], destination: str = "", origin: str = ""
) -> tuple[str, str]:
    """The first of these words that a captain reads as an intent, for `destination` and from
    `origin` where they are given, and "" after it; or "" and why the first of them was not.
''')
sub(C, '''        if intent.destination == destination and (not origin or intent.origin == origin):
            return words, ""
''', '''        if destination in ("", intent.destination) and origin in ("", intent.origin):
            return words, ""
''')
B="freesail/world/business.py"
sub(B, '''        if passed or len(lines) > (1 if sold else 0):
            _tell(brain.vessel, world, lines)
''', '''        if len(lines) > bool(sold):  # something passed over, and not only no route
            _tell(brain.vessel, world, lines)
''')
F="freesail/world/fishing.py"
sub(F, '''        ports = getattr(world, "ports", None)
        found = (
            ports.find(intent.origin)
            if ports is not None and getattr(ports, "ports", None)
            else None
        )
        name = found.name if found is not None else intent.origin
        captain.set_intent(f"run home to {name}")
        captain.role = "fisherman"
''', '''        words, why = homeward(world, intent.origin)
        captain.set_intent(words, free=bool(why))
        if why:
            world.record(
                Severity.NOTABLE,
                "captain.intent",
                f"The hours are done and the captain can lay no course home: {why}.",
                data={"intent": words, "why": why},
            )
        captain.role = "fisherman"
''')
sub(F, '''def captain_work(''', '''def homeward(world: Any, origin: str) -> tuple[str, str]:
    """The words of a fisherman's run home to the port she sailed from, by its name, else by
    its id; and why no captain reads them, "" where one does. Where none does (carried fault
    341: read strictly, they stopped the game) her captain takes them as a free intent and
    lies her to, and the why is said."""
    from freesail.world.captains import first_read, port_words

    ports = getattr(world, "ports", None)
    found = ports.find(origin) if ports is not None and getattr(ports, "ports", None) else None
    said = [f"run home to {n}" for n in port_words(found, origin)] or ["run home"]
    words, why = first_read(world, said, found.id if found is not None else "")
    return words or said[0], why


def captain_work(''')
R="freesail/world/brains.py"
sub(R, '''        home = intent.origin
        port = getattr(self.world, "ports", None)
        found = port.find(home) if port is not None and getattr(port, "ports", None) else None
        name = found.name if found is not None else home
        self.set_intent(f"run home to {name}")
''', '''        words, why = fishing.homeward(self.world, intent.origin)
        self.set_intent(words, free=bool(why))
        if why:
            from freesail.world.regimes import _story

            _story(self.vessel, p.tick, f"the hours done, and no course home: {why}")
''')
