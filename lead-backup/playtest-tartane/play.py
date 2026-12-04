"""The lead's playtest (a): the tartane as a player meets her. argv: tree, ship file, wind kn,
script name. The tree is put first on the path; nothing is written into it."""
import math
import sys

tree, path, wind_kn, which = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
sys.path.insert(0, tree)
import os  # noqa: E402

os.chdir(tree)
from freesail.api.session import make_world  # noqa: E402
from freesail.core.world import Scenario  # noqa: E402

KN = 1.9438


def world(heading, speed, hour=10):
    sc = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=wind_kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        ship_speed_kn=speed,
    )
    return make_world(7, path, sc)


seen = 0


def lines(w, skip=("clock.bell", "order.accepted")):
    global seen
    allv = w.log.all()
    out = [e for e in allv[seen:] if e.kind not in skip]
    seen = len(allv)
    return out


def state(w):
    hd = math.degrees(w.ship.heading) % 360
    wd = math.degrees(w.wind.direction_from) % 360
    off = abs((hd - wd + 180) % 360 - 180)
    t = w.log.all()[-1].tick if w.log.all() else 0
    return f"[last line t={t:5d} head {hd:5.1f} off the wind {off:5.1f} way {w.ship.dyn.speed * KN:5.2f} kn]"


def say(w, order, secs):
    r = w.submit(order)
    print(f">> {order}   ({r.kind}) {r.text[:300]}")
    w.run(secs)
    for e in lines(w):
        print(f"     {e.tick:6d} {e.kind}: {e.text[:260]}")
    print("   ", state(w))


if which == "passage":
    w = world(90.0, 0.0)
    w.run(5)
    lines(w)
    print(state(w))
    say(w, "set plain sail", 900)
    say(w, "steer 90", 600)
    say(w, "steer 60", 600)
    say(w, "trim sails", 300)
    say(w, "tack ship", 900)
    say(w, "steer 300", 600)
    say(w, "wear ship", 900)
    say(w, "steer 180", 600)
    say(w, "set all sail", 600)
    say(w, "heave to", 900)
    say(w, "fill away", 600)
    say(w, "shorten sail", 600)
    say(w, "take in all sail", 900)
elif which == "handwork":
    w = world(60.0, 4.0)
    w.run(5)
    lines(w)
    say(w, "set plain sail", 900)
    say(w, "take in the topsail", 400)
    say(w, "set the topsail", 400)
    say(w, "reef the mainsail", 600)
    say(w, "shake out the reef", 600)
    say(w, "set the square sail", 600)
    say(w, "take in the square sail", 600)
    say(w, "clear for action", 600)
    say(w, "run out the guns", 300)
    say(w, "hoist out the boat", 300)
    say(w, "haul up the boat", 300)
    say(w, "square the yards", 200)
    say(w, "brace sharp up", 300)
    say(w, "lie a-try", 900)
    say(w, "fill away", 600)
    say(w, "status", 5)
