"""The lead's playtest (a), second part: her tack, and the guarda-costa cleared and fought.
argv: tree, file, wind kn, script."""
import math
import os
import sys

tree, path, wind_kn, which = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
sys.path.insert(0, tree)
os.chdir(tree)
from freesail.api.session import make_world  # noqa: E402
from freesail.core.world import Scenario  # noqa: E402

KN = 1.9438
sc = Scenario(wind_from_deg=0.0, wind_speed_kn=wind_kn, gustiness=0.0, variability=0.0,
              ship_heading_deg=90.0, ship_speed_kn=0.0)
w = make_world(7, path, sc)
seen = 0


def say(order, secs, quiet=("clock.bell", "order.accepted", "ship.leeway")):
    global seen
    r = w.submit(order)
    print(f">> {order}   ({r.kind}) {r.text[:320]}")
    w.run(secs)
    for e in w.log.all()[seen:]:
        if e.kind not in quiet and e.kind != "order.rejected":
            print(f"     {e.tick:6d} {e.kind}: {e.text[:250]}")
    seen = len(w.log.all())
    hd = math.degrees(w.ship.heading) % 360
    off = abs((hd + 180) % 360 - 180)
    print(f"    [head {hd:5.1f} off the wind {off:5.1f} way {w.ship.dyn.speed * KN:5.2f} kn]")


say("set plain sail", 700)
say("trim sails", 500)
if which == "tack":
    say("steer 68", 300)
    say("trim sails", 400)
    say("tack ship", 900)
    say("trim sails", 400)
    say("tack ship and leave the lateens", 900)
    say("shift the mainsail", 700)
    say("trim sails", 300)
elif which == "fight":
    say("clear for action", 900)
    say("beat to quarters", 300)
    say("run out the guns", 300)
    say("run out the larboard guns", 300)
    say("fire the larboard guns", 120)
    say("fire", 120)
    say("secure the guns", 600)
elif which == "blow":
    say("steer 68", 300)
    say("reef the topsail", 500)
    say("take in the topsail", 400)
    say("reef the mainsail", 600)
    say("shorten sail", 600)
    say("lie a-try", 900)
    say("fill away", 900)
