import pathlib
p = pathlib.Path("tests/test_business.py"); t = p.read_text(encoding="utf-8")
i = t.index("\n\n# ---------------------------------------------------------------------------\n# A port no captain finds never stops the game")
t = t[:i] + '''

# ---------------------------------------------------------------------------
# A port no captain finds never stops the game (carried fault 341)
# ---------------------------------------------------------------------------

# Names that the words of an intent do not carry whole: the article struck off the words and
# not off the name (the Goletta's own, which stopped a game), the forms' own joints within a
# name, a name of nothing but marks, one of the article alone, and none at all.
ODD_NAMES = [
    "the Goletta, the road of Tunis",
    "Nowhere, of no chart",
    "the Road to Ruin",
    "Anywhere from Hence",
    "Hull via Goole",
    "Berth within 5 miles",
    "...",
    "the",
    "",
]


def _put_far(w, description, name, position, intent):
    w.vessels.serial += 1
    v = vessel_from_spec(
        w,
        {
            "description": description,
            "name": name,
            "nation": "britain",
            "position": position,
            "goal": "bound for Plymouth",
            "intent": intent,
        },
        w.vessels.serial,
    )
    w.vessels.add(v)
    return v


def _trader_in_brest(w):
    """A far trader come in to Brest with her cargo, her wait there out."""
    at = w.ports.ports["brest"].anchorage.position
    v = _put_far(
        w, "merchant brig", "Two Brothers", at, "trade 40 tons of tin from Falmouth to Brest"
    )
    v.brain.state, v.brain._state_entered = "in port", -(10**7)
    return v


def _lose(monkeypatch, w, *port_ids):
    """The ports that no captain finds, by a name or by an id: nothing in the World's ports
    or on its chart answers to either."""
    lost = [w.ports.ports[i] for i in port_ids]
    for n, port in enumerate(lost):
        port.id, port.name = f"lost-{n}", f"the Road to Ruin {n}"
    find = w.ports.find
    monkeypatch.setattr(
        w.ports, "find", lambda words: None if (p := find(words)) in lost else p, raising=False
    )


@pytest.mark.parametrize("name", ODD_NAMES)
def test_a_trader_sails_again_whatever_the_ports_are_named(name):
    """The world's business writes her next voyage from the ports' names. Where no captain
    reads the port she lies in or the one she is for by its name, it is read by its id, and
    the voyage is the one she would have had."""
    w = world_with(None)
    v = _trader_in_brest(w)
    w.ports.ports["falmouth"].name = name
    w.ports.ports["brest"].name = f"{name} below" if name else ""
    w.run(120)
    intent = v.brain.intent
    assert w.clock.tick == 120 and not v.done
    assert (intent.kind, intent.origin, intent.destination) == ("trade", "brest", "falmouth")
    assert "bought for" in v.story[-1][1] and "no voyage" not in v.story[-1][1]


def test_a_port_that_no_captain_finds_is_passed_over_for_the_next_and_said(monkeypatch):
    """Her port of lading lost to every captain: the next best route is taken, nothing is
    bought for the one passed over, and her story says which it was and why."""
    w = world_with(None)
    v = _trader_in_brest(w)
    _lose(monkeypatch, w, "falmouth")
    w.run(120)
    assert w.clock.tick == 120 and not v.done
    intent = v.brain.intent
    assert (intent.kind, intent.origin, intent.destination) == ("trade", "brest", "plymouth")
    told = v.story[-1][1]
    assert told.count("no voyage to the Road to Ruin 0: ") == 1 and "names no" in told, told
    bought = [t for t in w.ports.ports["brest"].market.net_sold.values() if t < 0]
    assert bought == [-40.0]


def test_a_trader_with_no_port_that_a_captain_finds_is_gone_and_the_game_goes_on(monkeypatch):
    """Every port lost: no route and no way home. Her cargo is sold, she is gone from the sea
    as a trader with no route always was, the reason is in her story, and the clock runs."""
    w = world_with(None)
    v = _trader_in_brest(w)
    _lose(monkeypatch, w, "falmouth", "plymouth")
    w.run(120)
    assert w.clock.tick == 120 and v.done
    told = v.story[-1][1]
    assert "40 tons of tin sold at Brest" in told
    assert "no voyage to the Road to Ruin 1: " in told
    assert "no voyage home to the Road to Ruin 0: " in told


@pytest.mark.parametrize("crewed", [False, True], ids=["far", "crewed"])
@pytest.mark.parametrize("name", [*ODD_NAMES, None])
def test_a_fisherman_goes_home_whatever_her_port_is_named_and_lies_to_when_it_is_lost(
    monkeypatch, name, crewed
):
    """A smack's trip done, far or with her company aboard: home by the port's name or its
    id; and with the port lost to every captain (None here) she lies to and it is said, and
    the clock runs."""
    w = world_with(None, lat=50.18, lon=-4.40)
    if not crewed:
        w.crewed_settings = {"cap": 0}
    v = _put_far(
        w,
        "smack",
        "Brothers",
        {"lat_deg": 50.18, "lon_deg": -4.45},
        "fish on the oozy ground off the Eddystone for 1 hours from Plymouth",
    )
    w.run(120)
    assert (v.crew is not None) is crewed
    if name is None:
        _lose(monkeypatch, w, "plymouth")
    else:
        w.ports.ports["plymouth"].name = name
    for body in (v.brain, v.crew.captain) if crewed else (v.brain,):
        body._business["fishing_s"] = 3600.0
    w.run(180)
    assert w.clock.tick == 300 and not v.done
    captain = v.crew.captain if crewed else v.brain
    intent = captain.intent
    assert captain.role == "fisherman"
    if name is not None:
        assert (intent.kind, intent.destination) == ("home", "plymouth")
        return
    assert intent.kind == "free"
    log = v.crew.own.log if crewed else None
    print(log, v.story)
'''
p.write_text(t, encoding="utf-8")
b = pathlib.Path("freesail/world/business.py"); s = b.read_text()
s = s.replace('''        lines.append(
            f"sailing home to {home.name} empty" if words else f"no voyage home to {home.name}: {why}"
        )
''','''        if words:
            lines.append(f"sailing home to {home.name} empty")
        else:
            lines.append(f"no voyage home to {home.name}: {why}")
''')
b.write_text(s)
