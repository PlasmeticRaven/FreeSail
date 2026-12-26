"""Carried fault 450, this piece's share: what the officer's reports ask at every tick. Since an
order at the prompt musters her people (af6f88e8), who holds the officers' stations was asked at
every tick of every ship, some three in the hundred of a tick of one ship, and answered nothing
while her captain was on deck. Counted, and not timed."""

from __future__ import annotations

from typing import Any

from freesail.agents import watches
from freesail.world import reports
from freesail.world.stations import Stations
from tests.test_knowledge import _officer_seated, world_at


def _asked(monkeypatch: Any, w: Any, ticks: int) -> tuple[int, int]:
    """(How often who holds them was asked in so many ticks, how often a station's binding was.)"""
    held, bound, real, binding = [], [], watches.held_officers, Stations.binding
    monkeypatch.setattr(watches, "held_officers", lambda s: held.append(1) or real(s))
    monkeypatch.setattr(Stations, "binding", lambda s, name: bound.append(1) or binding(s, name))
    for _ in range(ticks):
        reports.tick(w)
    monkeypatch.undo()
    return len(held), len(bound)


def test_with_her_captain_on_deck_nobody_asks_who_holds_the_officers_stations(monkeypatch):
    w = world_at()
    w.submit("set plain sail")
    assert _asked(monkeypatch, w, 60) == (0, 0)
    _officer_seated(w)
    assert _asked(monkeypatch, w, 60)[0] == 0


def test_with_nobody_seated_in_her_no_binding_is_read(monkeypatch):
    w = world_at()
    w.submit("set plain sail")
    bound: list[int] = []
    binding = Stations.binding
    monkeypatch.setattr(Stations, "binding", lambda s, name: bound.append(1) or binding(s, name))
    assert watches.held_officers(w) == [] and not bound
    monkeypatch.undo()
    seated = _officer_seated(w)
    assert watches.held_officers(w) == [seated]
