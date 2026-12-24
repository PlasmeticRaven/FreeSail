bringing up nodes...
bringing up nodes...

........................................................................ [ 13%]
........................................................................ [ 26%]
....................................F................................... [ 39%]
...............................................................F........ [ 52%]
........................................................................ [ 65%]
........................................................................ [ 78%]
........................................................................ [ 91%]
................................................                         [100%]
=================================== FAILURES ===================================
___________________ test_every_door_says_who_gives_the_order ___________________
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3

monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7f4c3132e110>

    def test_every_door_says_who_gives_the_order(monkeypatch):
        """The door reads an order as its giver gives it (`_as_the_giver`): the page's and the
        console's prompt pass the person seated at it, and a station's door the station's holder.
        The captain is below and may not order the chase; the officer on deck may, so that his is a
        guess at her name, and the captain's would be refused for the place."""
        w, v = _with_a_cutter(6.0)
        w.run(120)
        assert not sail_keys.name_known(w, v)
        assert w.submit("go below").kind != "order.rejected"
        w.run(60)
        line = f"chase the {v.name}"
        guess = f"Nothing in sight answers to {quoted_words(v.name)!r}"
        on_deck = SimpleNamespace(agent=SimpleNamespace(released=False), order_actor="the master")
        d, out = Driver(w), StringIO()
        d.hold()
        monkeypatch.setattr(d, "emit_snapshot", lambda: None)  # the seat here is a name and no more
        console = Console(w, out=out)
    
        def at_the_console() -> str:
            before = len(out.getvalue())
            console.handle_line(line)
            return out.getvalue()[before:]
    
        at = {
            "the page": lambda: d.submit(line).text,
            "the console": at_the_console,
        }
        for seat, guessed in ((None, False), (on_deck, True)):
            w.player_seat = seat
            for where, order in at.items():
>               said = order()
                       ^^^^^^^

tests/test_sail_keys_guards.py:242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_sail_keys_guards.py:236: in <lambda>
    "the page": lambda: d.submit(line).text,
                        ^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <freesail.ui.server.Driver object at 0x7f4c31479d90>
text = 'chase the Renard'

    def submit(self, text: str) -> Event:
        with self.lock:
            if self._stopped() and str(text).lower().split()[:1] not in (["save"], ["state"]):
                return self._say_fault()  # no order to a world left part-way through a tick
            asked = self._console_query(text)
            if asked is not None:
                # the console's own queries (package 45c, the owner's interview of
                # 2026-10-15: `muster` worked at the console and not in the browser): the
                # lines sent to the pages as the master's slate is, never journaled
                self._emit({"type": "event", "event": event_dict(asked)})
                return asked
            path = read_standing_orders_path(text)
            if path is not None:
                # the driver's command, as in the console (spec M4 §3): reading the disk
                # is the driver's business; each order in the file is journaled
                return self._read_standing_orders(path)
            path = save_path(text)
            if path is not None:
                # `save PATH`, as in the console: writing the disk is the driver's too
                return self._save(path)
            moved = self._drivers_eye(text)
            if moved is not None:
                # `follow "X"` and `look at <where>` typed at the order line (package 65,
                # step 4; decision 62): the owner's eye, the driver's as at the console, and
                # never an order of the game; refused in words to the pages alone
                return moved
            live = live_world_order(text)
            if live is not None:
                from freesail.agents import director as director_mod
    
                why = director_mod.uncallable_seat(self.world, live)
                if why:
                    # a seat for a model the harbour's settings cannot call (package 67):
                    # refused before the World, so that no log or save depends on them
                    told = Event(
                        tick=self.world.clock.tick,
                        ship_time=self.world.clock.ship_time,
                        severity=Severity.ROUTINE,
                        kind="query.seat_refused",
                        text=f"The seat was not held: {why}.",
                        actor="driver",
                        data={},
                    )
                    self._emit({"type": "event", "event": event_dict(told)})
                    return told
                # the live world order (package 43; spec M6 §23): the owner's, as at the console
                e = self.world.world_order(live, source=LIVE_WORLD_ORDER_SOURCE)
                if not self._ease_for_station():
                    self.emit_snapshot()
                return e
            seat = getattr(self.world, "player_seat", None)
            # at the door (carried fault 127): a sail's key taken into her name or the lookout's
            # words; her id, or a name the deck has not had, refused to the asker alone where the
            # order takes a sail's name (`door_order`)
            active = seat is not None and not seat.agent.released
            actor = seat.order_actor if active else "captain"
            given, guess = text, None
>           if not (active and glass_from_below(self.world, seat.station.name, text)):
                                                            ^^^^^^^^^^^^
E           AttributeError: 'types.SimpleNamespace' object has no attribute 'station'

freesail/ui/server.py:720: AttributeError
______________ test_tell_is_an_order_journaled_and_logged_notable ______________
[gw0] linux -- Python 3.11.18 /usr/local/bin/python3

    def test_tell_is_an_order_journaled_and_logged_notable():
        world = point_world()
        h, _ = stationed(world, ["Aye."], loop=True)
        world.run(30)
        e = world.submit(f"tell the watcher {WORDS}")
        assert e.kind == "agent.told" and e.severity is Severity.NOTABLE
>       assert e.text == f"The captain to the watcher: {WORDS}"
E       assert "The captain ...ptain's word." == 'The captain ... on the glass'
E         
E         Skipping 63 identical leading characters in diff, use -v to show
E         - n the glass
E         + n the glass. The watcher may make for falmouth, by the captain's word.

tests/test_tell.py:81: AssertionError
=========================== short test summary info ============================
FAILED tests/test_sail_keys_guards.py::test_every_door_says_who_gives_the_order
FAILED tests/test_tell.py::test_tell_is_an_order_journaled_and_logged_notable
2 failed, 550 passed in 1371.30s (0:22:51)
fast tier: 28 slow tests left out; run them with: python -m pytest --slow (the slow tier alone: -m slow)
exit 1
FF                                                                       [100%]
=================================== FAILURES ===================================
___________________ test_every_door_says_who_gives_the_order ___________________

monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7f5434fcf950>

    def test_every_door_says_who_gives_the_order(monkeypatch):
        """The door reads an order as its giver gives it (`_as_the_giver`): the page's and the
        console's prompt pass the person seated at it, and a station's door the station's holder.
        The captain is below and may not order the chase; the officer on deck may, so that his is a
        guess at her name, and the captain's would be refused for the place."""
        w, v = _with_a_cutter(6.0)
        w.run(120)
        assert not sail_keys.name_known(w, v)
        assert w.submit("go below").kind != "order.rejected"
        w.run(60)
        line = f"chase the {v.name}"
        guess = f"Nothing in sight answers to {quoted_words(v.name)!r}"
        on_deck = SimpleNamespace(agent=SimpleNamespace(released=False), order_actor="the master")
        d, out = Driver(w), StringIO()
        d.hold()
        monkeypatch.setattr(d, "emit_snapshot", lambda: None)  # the seat here is a name and no more
        console = Console(w, out=out)
    
        def at_the_console() -> str:
            before = len(out.getvalue())
            console.handle_line(line)
            return out.getvalue()[before:]
    
        at = {
            "the page": lambda: d.submit(line).text,
            "the console": at_the_console,
        }
        for seat, guessed in ((None, False), (on_deck, True)):
            w.player_seat = seat
            for where, order in at.items():
>               said = order()
                       ^^^^^^^

tests/test_sail_keys_guards.py:242: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_sail_keys_guards.py:236: in <lambda>
    "the page": lambda: d.submit(line).text,
                        ^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <freesail.ui.server.Driver object at 0x7f5434356d90>
text = 'chase the Renard'

    def submit(self, text: str) -> Event:
        with self.lock:
            if self._stopped() and str(text).lower().split()[:1] not in (["save"], ["state"]):
                return self._say_fault()  # no order to a world left part-way through a tick
            asked = self._console_query(text)
            if asked is not None:
                # the console's own queries (package 45c, the owner's interview of
                # 2026-10-15: `muster` worked at the console and not in the browser): the
                # lines sent to the pages as the master's slate is, never journaled
                self._emit({"type": "event", "event": event_dict(asked)})
                return asked
            path = read_standing_orders_path(text)
            if path is not None:
                # the driver's command, as in the console (spec M4 §3): reading the disk
                # is the driver's business; each order in the file is journaled
                return self._read_standing_orders(path)
            path = save_path(text)
            if path is not None:
                # `save PATH`, as in the console: writing the disk is the driver's too
                return self._save(path)
            moved = self._drivers_eye(text)
            if moved is not None:
                # `follow "X"` and `look at <where>` typed at the order line (package 65,
                # step 4; decision 62): the owner's eye, the driver's as at the console, and
                # never an order of the game; refused in words to the pages alone
                return moved
            live = live_world_order(text)
            if live is not None:
                from freesail.agents import director as director_mod
    
                why = director_mod.uncallable_seat(self.world, live)
                if why:
                    # a seat for a model the harbour's settings cannot call (package 67):
                    # refused before the World, so that no log or save depends on them
                    told = Event(
                        tick=self.world.clock.tick,
                        ship_time=self.world.clock.ship_time,
                        severity=Severity.ROUTINE,
                        kind="query.seat_refused",
                        text=f"The seat was not held: {why}.",
                        actor="driver",
                        data={},
                    )
                    self._emit({"type": "event", "event": event_dict(told)})
                    return told
                # the live world order (package 43; spec M6 §23): the owner's, as at the console
                e = self.world.world_order(live, source=LIVE_WORLD_ORDER_SOURCE)
                if not self._ease_for_station():
                    self.emit_snapshot()
                return e
            seat = getattr(self.world, "player_seat", None)
            # at the door (carried fault 127): a sail's key taken into her name or the lookout's
            # words; her id, or a name the deck has not had, refused to the asker alone where the
            # order takes a sail's name (`door_order`)
            active = seat is not None and not seat.agent.released
            actor = seat.order_actor if active else "captain"
            given, guess = text, None
>           if not (active and glass_from_below(self.world, seat.station.name, text)):
                                                            ^^^^^^^^^^^^
E           AttributeError: 'types.SimpleNamespace' object has no attribute 'station'

freesail/ui/server.py:720: AttributeError
______________ test_tell_is_an_order_journaled_and_logged_notable ______________

    def test_tell_is_an_order_journaled_and_logged_notable():
        world = point_world()
        h, _ = stationed(world, ["Aye."], loop=True)
        world.run(30)
        e = world.submit(f"tell the watcher {WORDS}")
        assert e.kind == "agent.told" and e.severity is Severity.NOTABLE
>       assert e.text == f"The captain to the watcher: {WORDS}"
E       assert "The captain ...ptain's word." == 'The captain ... on the glass'
E         
E         Skipping 63 identical leading characters in diff, use -v to show
E         - n the glass
E         + n the glass. The watcher may make for falmouth, by the captain's word.

tests/test_tell.py:81: AssertionError
=========================== short test summary info ============================
FAILED tests/test_sail_keys_guards.py::test_every_door_says_who_gives_the_order
FAILED tests/test_tell.py::test_tell_is_an_order_journaled_and_logged_notable
2 failed in 12.45s
bringing up nodes...
bringing up nodes...

.....................F                                                   [100%]
=================================== FAILURES ===================================
__________ test_the_filters_cost_measured_with_three_stations_seated ___________
[gw1] linux -- Python 3.11.18 /usr/local/bin/python3

    @pytest.mark.pace
    def test_the_filters_cost_measured_with_three_stations_seated():
        """Truth 7-386 (informative, `pace`): the frigate under plain sail with three fakes
        seated (the captain's, the officer's and the lookout's stations, each standing by a
        glass) in truth 51's form (a thousand ticks to settle, the best of three thousands),
        `knowledge: place` against `knowledge: all` on the same tree. The filter is a lookup a
        line and a set test a row at a sampling point, and the per-tick scan of a stand-by's new
        lines; asserted within a band: the rule costs under a fifth of the pace."""
        import time
    
        def measure(knowledge: str) -> float:
            w = world_at(knowledge=knowledge)
            for make in (captain, officer, lookout):
                seated(w, [reply("", call("stand_by", until="a glass"))], make=make, every=1800)
            w.run(1000)
            best = 0.0
            for _ in range(3):
                t0 = time.perf_counter()
                w.run(1000)
                best = max(best, 1000 / (time.perf_counter() - t0))
            return best
    
        ruled, free = measure("place"), measure("all")
        print(f"three stations seated: knowledge place {ruled:.0f} ticks a second; all {free:.0f}")
        # the band is wide for the machine's noise (the two measures a minute apart differ by a
        # tenth either way on four cores); the figures are the record
>       assert ruled >= 0.7 * free, (ruled, free)
E       AssertionError: (236.45670186511163, 448.26743669644634)
E       assert 236.45670186511163 >= (0.7 * 448.26743669644634)

tests/test_knowledge.py:516: AssertionError
----------------------------- Captured stdout call -----------------------------
three stations seated: knowledge place 236 ticks a second; all 448
============================= slowest 5 durations ==============================
138.57s call     tests/test_knowledge.py::test_a_passage_with_a_captain_below_reported_to_called_and_writing_replays_by_both_roads
128.98s call     tests/test_knowledge.py::test_the_rules_officer_reports_to_the_captain_below_a_minute_later_and_not_on_deck
47.04s call     tests/test_knowledge.py::test_the_masters_days_work_is_done_in_the_gunroom_by_the_rules_master_and_a_model_alike
45.59s call     tests/test_knowledge.py::test_the_boats_report_at_the_quay_reaches_the_captain_ashore_and_nothing_else_of_the_ship
42.48s call     tests/test_knowledge.py::test_the_console_shows_the_captain_what_reaches_him_where_he_is
=========================== short test summary info ============================
FAILED tests/test_knowledge.py::test_the_filters_cost_measured_with_three_stations_seated
1 failed, 21 passed in 447.56s (0:07:27)
exit 1
