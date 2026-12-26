"""Reproduce the three handoffs from review 7 against the game in the current directory."""

import sys
from pathlib import Path


def main(case):
    sys.path.insert(0, str(Path.cwd()))
    from freesail.physics import strain
    from freesail.ship.parts import SailState
    from freesail.world import crews
    from tests.test_crews import _frigate_and_the_brig_x_on_the_sea

    w, v, h = _frigate_and_the_brig_x_on_the_sea()
    h.captain.seated = True

    def distance(far):
        w.crewed_settings = crews.crewed_settings_of({"range_nm": 0.1} if far else {})
        crews.switch(w)
        assert v.crew is h and h.shape == ("far" if far else "full"), h.shape

    def order(text):
        event = h.submit(text, actor="the captain")
        print(w.clock.tick, text, event.kind)
        w.run(60)
        assert h.shape == "far"

    tops = [h.ship.sails[s] for s in h.ship.groups["topsails"]]
    if case == "damage":
        sail = tops[0]
        assert sail.is_set
        strain._blow_out(h.ship, strain.strain_state(h.ship), sail, 2.0)
        distance(True)
        print("left", sail.state.name, v.damage["sails_blown_out"])
        order("reef the topsails")
        distance(False)
        print("met", sail.state.name, v.damage["sails_blown_out"])
        after = sail.state
        distance(True)
        print("left again", v.damage["sails_blown_out"])
        assert after == SailState.BLOWN_OUT and v.damage["sails_blown_out"] == 1, (
            "lost the casualty"
        )
    elif case == "canvas":
        for text in ("reef the topsails", "make sail"):
            distance(True)
            order(text)
            distance(False)
            print("met", v.sail_state, "/", crews._sail_state_of(h), [s.reefs for s in tops])
        promised = v.sail_state
        distance(True)
        print("left again", v.sail_state)
        w.run(60)
        print("next minute", v.sail_state)
        assert promised == "under plain sail" and not any(s.reefs for s in tops), "reefs remain"
    elif case == "hold":
        distance(True)
        order("heave to")
        assert v.plan[0][0] == "lie_to"
        distance(False)
        w.run(5)
        print("met", v.plan[0][0], h.readings.value("manoeuvre_in_hand"))
        distance(True)
        print("left again", v.plan[0][0])
        w.run(60)
        print("next minute", v.plan[0][0], v.sail_state, round(v.speed_kn, 1))
        assert v.plan[0][0] == "lie_to", "lost the order"
    else:
        raise SystemExit("choose damage, canvas or hold")


if __name__ == "__main__":
    main(sys.argv[1])
