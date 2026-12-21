# The owner's notes of play, 21 December 2026 (the first of milestone 8a)

The owner played the provisional build of 18 December (`claude/trial-5`: the trunk with the view's steps 3 to 7, the xebec, the lateen order words' follow-up and three mends not yet merged; its own `PROVISIONAL.md` says what it held) from 19 to 21 December, and handed the lead twenty numbered notes and four saved games on the 21st. The owner's words with them: "Hey, usage is back, and some playtesting is done, as usual, and notes. This time, I had some experimental changes made during playtesting as well, which I'll get sent to you the same way as before, or I could have Codex put it on a branch. Anyway, here's the notes and saves so far, though some of these notes have been addressed in the experimental versions, mainly the terrain jittering in the view, and some fixes for stations waking and the director." And of the two exceptions in notes 3 and 10: "The experimental version is going up under codex/consultant soon, and those crashes were one thing fixed in it."

- The notes below are the owner's, word for word. Of the two tracebacks only the game's own frames are kept, with the paths of the owner's machine cut down to the repository's; nothing else is changed.
- The saves stay with the lead and are not in the repository: `m8a-polacre-privateer-in-roscoff-5.json`, `m8a-xebec-brig-action.json`, `m8a-xebec-privateer-in-brest-4.json`, `tartane-merchant-anchored-in-roscoff.json`.
- `TRIAGE.md`, beside this file, is the triage of each note against the saves and the code, when it is written.
- The outside reviewer's experimental changes are on its own branch and are data: nothing of them merges but through the gate.

## The owner's twenty notes

    1. The land appears to "jiggle" or "morph" slightly in the viewer, seemingly depending on time.
    2. What does "a report" and "the boat's report" represent in stand-bys? I don't think I've ever seen one trigger.
    3. While anchored in Roscoff in a tartane as captain with a seated officer, I was sleep, and something caused an exception in the console. I don't have a save, since the game crashed, but here is the whole log from the command prompt:

    --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---

    "ERROR:    Exception in ASGI application
    Traceback (most recent call last):
        result = await app(  # type: ignore[func-returns-value]
        return await self.app(scope, receive, send)
        await super().__call__(scope, receive, send)
        await self.middleware_stack(scope, receive, send)
        raise exc
        await self.app(scope, receive, _send)
        response = await self.dispatch_func(request, call_next)
      File "freesail/ui/server.py", line 1683, in _revalidate_client_files
        response = await call_next(request)
        raise app_exc from app_exc.__cause__ or app_exc.__context__
        await self.app(scope, receive_or_disconnect, send_no_error)
      File "freesail/ui/guard.py", line 275, in __call__
        await self.app(scope, receive, send)
        await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
        raise exc
        await app(scope, receive, sender)
        await self.app(scope, receive, send)
        await self.middleware_stack(scope, receive, send)
        await route.handle(scope, receive, send)
        await super().handle(scope, receive, send)
        await self.app(scope, receive, send)
        await wrap_app_handling_exceptions(app, request)(scope, receive, send)
        raise exc
        await app(scope, receive, sender)
        response = await f(request)
        raw_response = await run_endpoint_function(
        return await run_in_threadpool(dependant.call, **values)
        return await anyio.to_thread.run_sync(func)
        return await get_async_backend().run_sync_in_worker_thread(
        return await future
        result = context.run(func, *args)
      File "freesail/ui/server.py", line 1530, in api_coast
        return JSONResponse(viewer_coast.coast_from(*asked))
      File "freesail/api/viewer_coast.py", line 232, in coast_from
        e = chart.elevation_at(Position(float(lat[i, j]), float(lon[i, j])))
      File "freesail/world/chart.py", line 1563, in elevation_at
        v = lv.elevation_at(pos.lat_deg, pos.lon_deg)
      File "freesail/world/chart.py", line 768, in elevation_at
        v00 = self.value(r0, c0)
      File "freesail/world/chart.py", line 750, in value
        t = self.tile(s, w)
      File "freesail/world/chart.py", line 720, in tile
        self._order.remove(key)
    ValueError: list.remove(x): x not in list
    Exception in thread Thread-3 (_clock_thread):
    Traceback (most recent call last):
        self.run()
        self._target(*self._args, **self._kwargs)
      File "freesail/ui/server.py", line 924, in _clock_thread
        owed = self._tick_owed(owed, period)
      File "freesail/ui/server.py", line 911, in _tick_owed
        self._run_ticks(n)
      File "freesail/ui/server.py", line 888, in _run_ticks
        self.world.tick()
      File "freesail/core/world.py", line 2746, in tick
        self._tick_chart()
      File "freesail/core/world.py", line 1771, in _tick_chart
        self.ground.tick()
      File "freesail/world/ground.py", line 161, in tick
        touched = chart.aground(pos, ship.heading, length, draught, _heel(ship), tide_m=tide_m)
      File "freesail/world/chart.py", line 1839, in aground
        floor = self.tile_min_depth(pos)
      File "freesail/world/chart.py", line 1810, in tile_min_depth
        t = lv.tile_at(pos.lat_deg, pos.lon_deg)
      File "freesail/world/chart.py", line 740, in tile_at
        return self.tile(*self.corner_of_cell(int(math.floor(row)), int(math.floor(col))))
      File "freesail/world/chart.py", line 720, in tile
        self._order.remove(key)
    ValueError: list.remove(x): x not in list
    ERROR:    Traceback (most recent call last):
        return runner.run(main)
        return self._loop.run_until_complete(task)
        self.run_forever()
        super().run_forever()
        self._run_once()
        handle._run()
        self._context.run(self._callback, *self._args)
        with self.capture_signals():
        next(self.gen)
        signal.raise_signal(captured_signal)
        raise KeyboardInterrupt()
    KeyboardInterrupt

    During handling of the above exception, another exception occurred:

    Traceback (most recent call last):
        await receive()
        return await self.receive_queue.get()
        await getter
    asyncio.exceptions.CancelledError"

    --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---

    4. Visible reefs for lateens in the new viewer.
    5. Are our test suites made out of unit tests, per the standard definition? I'd like to understand the exact principles behind our testing suite so I can make informed decisions about it, especially for Stage 2 and actually adjusting tests.
    6. Gold standard for fleet action: two 4-ship lines of opposing nations, which can both hold the line of battle, follow the signals of their commodore, and fight the action by the rules captains, human commodore, agent commodores over rules captains, and agents seated on every ship. The standard is that the line holds when ordered to do so, and only breaks down by a feasible real reason, not a failure of the harness or rules. Deviation from a perfect two line action is acceptable, but it must be *possible* for the action to be fought in formation. This gold standard is not for *every* such action, but only as a proof of it not being a fluke.
    7. A ship in sight hauling down their colours at sunset during an action might read as their colours being struck by a model reading the log.
    8. Overall first impressions are very solid for the land, it is extremely refreshing to be able to do visual pilotage in places like Falmouth and Bas.
    9. Just to make sure for myself, was the ship view tool supposed to provide the WebGL view for models on the trial-5 version? Currently, it does not seem to by default.
    10. Another exception, also in Bas and this time with the polacre, while aground and trying to weigh off. The log:

    --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---

    "Exception in thread Thread-3 (_clock_thread):
    Traceback (most recent call last):
        self.run()
        self._target(*self._args, **self._kwargs)
      File "freesail/ui/server.py", line 924, in _clock_thread
        owed = self._tick_owed(owed, period)
      File "freesail/ui/server.py", line 911, in _tick_owed
        self._run_ticks(n)
      File "freesail/ui/server.py", line 888, in _run_ticks
        self.world.tick()
      File "freesail/core/world.py", line 2746, in tick
        self._tick_chart()
      File "freesail/core/world.py", line 1771, in _tick_chart
        self.ground.tick()
      File "freesail/world/ground.py", line 161, in tick
        touched = chart.aground(pos, ship.heading, length, draught, _heel(ship), tide_m=tide_m)
      File "freesail/world/chart.py", line 1839, in aground
        floor = self.tile_min_depth(pos)
      File "freesail/world/chart.py", line 1810, in tile_min_depth
        t = lv.tile_at(pos.lat_deg, pos.lon_deg)
      File "freesail/world/chart.py", line 740, in tile_at
        return self.tile(*self.corner_of_cell(int(math.floor(row)), int(math.floor(col))))
      File "freesail/world/chart.py", line 720, in tile
        self._order.remove(key)
    ValueError: list.remove(x): x not in list"

    --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---

    11. Compression to return to the set compression after a sample which brought it to 1x closes, or all samples are closed if multiple are open, except on an urgent event on any stationed ship.
    12. With the "fine sail control" package, loosing sail versus setting sail, the multiple states of sail being set being more fully realized and standardized. Also for the viewer, to depict each state accurately.
    13. It seems that pilot requests/interaction by distant stationed ships might be interacting with the player instead.
    14. Director-specific stand-bys for general world events, events by hull, and harness/seating specific stand-bys (until a seat stood down, etc.)
    15. I could not fully tell, but it seemed that the Codex MCP director in my latest save still had their stand-bys interrupted regularly and frequently, but it may have truly been by their volition, I cannot tell from the door interface and their report alone.
    16. The physical launch system seems to work VERY WELL compared to the "systemic" launch where no actual hull is made. Cleanly took it to Vengeur, went aboard, collected Mr Pardo to the boat by his own order to go to the boat, went back in the boat, pulled for home and alongside, hoisted in, both Pardo and I back aboard, Pardo went to the boat from Liebre, put in the boat as the commander of it, pulled away towards Hirondelle, I saw him leaving in the viewer. Problems still remained, like the officer not having full authority over the boat while the only crew member aboard it. This should be the standard of any usage of a boat in the game, overall, once the couple small errors are fixed.
    17. Sleep refused while aboard another ship as the player captain.
    18. Purchasable tools (glasses, sextants, octants, chronometers), at specific ports that might reasonably sell them or could, by source, be confirmed to have sold them. Chronometers being quite rare and expensive. Possible extension to purchasable boats, refits of different guns, etc.
    19. Improved simulation of coastal wind/protection by terrain. A closed in harbor which is known in real life as a protected one should offer a lower sea and wind protection by the terrain and real conditions.
    20. Sighting and mark visibility by actual line of sight blocked by terrain.
