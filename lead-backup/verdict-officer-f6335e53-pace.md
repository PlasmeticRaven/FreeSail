FF                                                                       [100%]
=================================== FAILURES ===================================
_ test_truth_51_the_frigate_under_the_starter_routines_ticks_at_the_build_machines_floor _

    def test_truth_51_the_frigate_under_the_starter_routines_ticks_at_the_build_machines_floor():
        """Spec M4 §23, truth 51: "The frigate under the starter routines ticks at not less than
        the budget." The gate's day from the scenario file (the book read, plain sail and the
        royals set), a thousand ticks to settle, then the best of three runs of a thousand:
        at least BUILD_MACHINE_FLOOR ticks a second on the build machine. The spec's budget of
        3000 on the owner's machine would be 1500 here at the assumed ratio; the measured
        figure is about 1000, so the budget itself is not asserted (package 29's report)."""
        import time
    
        world, _, _ = the_gate_day(until=1000, saves=())
        best = 0.0
        for _ in range(3):
            t0 = time.perf_counter()
            world.run(1000)
            best = max(best, 1000 / (time.perf_counter() - t0))
>       assert best >= BUILD_MACHINE_FLOOR, f"{best:.0f} ticks a second"
E       AssertionError: 424 ticks a second
E       assert 424.1306897886856 >= 500.0

tests/test_known_truths.py:2226: AssertionError
_ test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor __

    def test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor():
        """Spec M5 §30 and package 32: the queries per tick with the region loaded (the
        grounding check every tick, short-circuited by the tile's minimum at sea; the lookout
        once a minute; the coast hook for the sea breeze and the fog) on the gate's day under
        systems, given a position off Falmouth: a thousand ticks to settle, the best of three
        thousands, at least BUILD_MACHINE_FLOOR. Measured on the build machine:
        docs/dev/TuningNotes.md, package 32."""
        import time
    
        from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    
        sf = load_scenario(GATE_5A_DAY)
        sf.scenario.position = dict(OFF_FALMOUTH)
        sf.scenario.latitude_deg = OFF_FALMOUTH["lat_deg"]
        sf.scenario.region = CHART_REGION
        world = make_scenario_world(sf)
        assert world.chart is not None and world.lookout is not None and world.systems.coast is not None
        begin(world, sf)
        run(world, 1000)
        best = 0.0
        for _ in range(3):
            t0 = time.perf_counter()
            world.run(1000)
            best = max(best, 1000 / (time.perf_counter() - t0))
>       assert best >= BUILD_MACHINE_FLOOR, f"{best:.0f} ticks a second"
E       AssertionError: 445 ticks a second
E       assert 444.6791856456866 >= 500.0

tests/test_known_truths.py:2844: AssertionError
=========================== short test summary info ============================
FAILED tests/test_known_truths.py::test_truth_51_the_frigate_under_the_starter_routines_ticks_at_the_build_machines_floor
FAILED tests/test_known_truths.py::test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor
2 failed, 922 deselected in 29.09s
