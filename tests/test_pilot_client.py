"""A pilot goes to the hull whose dealings sent for him, on the one shared sea."""

import pytest

from freesail import units
from freesail.world.crews import promote
from freesail.world.geo import bearing_and_distance
from tests.test_brains import put, world_at


def _client(world, position, name="Raven"):
    vessel = put(world, "cutter", "britain", position, "bound for Falmouth", name=name)
    return promote(world, vessel)


def test_pilot_closes_hails_boards_and_returns_to_his_client():
    world = world_at(49.5, -5.5)
    port = world.ports.find("Falmouth")
    client = _client(world, port.outer_road.position.advanced(2000, 0))
    dealings = client.dealings
    dealings._launch_cutter(port, "bring")
    cutter = dealings._cutter()
    for minute in range(1, 31):
        cutter.tick(world, 60)
        dealings._tick_pilot(minute * 60)
        if dealings.pilot is None and dealings.cutter_hailed and not dealings.hail_answer:
            dealings.answer_pilot("take the pilot")
        if dealings.pilot is not None:
            break
    pilot = dealings.pilot
    assert pilot is not None and pilot.hull == client.id
    assert world.dealings.pilot is None
    assert [e.kind for e in client.log if e.kind in ("port.pilot_hail", "port.pilot_aboard")] == [
        "port.pilot_hail",
        "port.pilot_aboard",
    ]
    dealings._launch_cutter(port, "fetch")
    fetch = dealings._cutter()
    for minute in range(31, 61):
        fetch.tick(world, 60)
        dealings._tick_pilot(minute * 60)
        if dealings.pilot is None:
            break
    assert dealings.pilot is None and pilot not in world.registry.persons()
    assert any(e.kind == "port.pilot_left" for e in client.log)


def test_interception_and_company_use_the_clients_velocity():
    world = world_at(49.5, -5.5)
    port = world.ports.find("Falmouth")
    client = _client(world, port.outer_road.position.advanced(2000, 0))
    client.ship.extra["water"] = (0.0, 0.0)
    client.ship.dyn.v = 0.0
    client.ship.dyn.heading = 0.0
    client.ship.dyn.u = units.knots_to_ms(3)
    client.dealings._launch_cutter(port, "bring")
    boat = client.dealings._cutter()
    boat.speed_kn = 6
    boat.tick(world, 60)
    # The client is due east and making north at half the cutter's pace.
    assert boat.heading_deg == pytest.approx(60, abs=0.1)
    client.dealings.answer_pilot("take the pilot")
    start = boat.position = client.position.advanced(0, -100)
    boat.tick(world, 60)
    expected = start.advanced(0, units.knots_to_ms(3) * 60)
    assert bearing_and_distance(expected, boat.position)[1] < 0.01


def test_simultaneous_requests_at_one_port_have_distinct_boats_and_pilots():
    world = world_at(49.5, -5.5)
    port = world.ports.find("Falmouth")
    world.own._position = station = port.outer_road.position
    clients = [world.own, _client(world, station), _client(world, station, "Harpy")]
    for client in clients:
        client.dealings._launch_cutter(port, "bring")
    boats = [client.dealings._cutter() for client in clients]
    assert boats[0].id == "falmouth-pilot-cutter-1"
    assert len({boat.id for boat in boats}) == len(clients)
    for client, boat in zip(clients, boats, strict=True):
        assert world.vessels.get(boat.id) is boat
        client.dealings._tick_pilot(60)
        client.dealings.answer_pilot("take the pilot")
        client.dealings._tick_pilot(120)
        assert client.dealings.pilot.hull == client.id
        assert boat.plan[0][0] == "lie_to"
    assert world.dealings.pilot.id == "pilot-falmouth-2"
    assert len({c.dealings.pilot.id for c in clients}) == len(clients)
