"""The musts and roads the readers laid on 5adc0782d, played again."""
import sys

from play import give, scene, show

G = [
    ("irons, larboard", ("larboard",), [("steer NW", 120), ("steer NE", 0)]),
    ("irons, larboard, 45 s", ("larboard",), [("steer NW", 45), ("steer NE", 0)]),
    ("irons, starboard", ("starboard",), [("steer NE", 120), ("steer NW", 0)]),
    ("dead before the wind", ("starboard",), [("steer SE", 30), ("steer S", 0)]),
    ("dead before, other", ("larboard",), [("steer SW", 30), ("steer S", 0)]),
    ("a shape over a held course", ("road",), [("steer SE by S", 45), ("steer W by N", 30),
                                               ("shape a course for Ushant", 0)]),
    ("points over a held course", ("road",), [("steer SE by S", 45), ("steer W by N", 30),
                                              ("bear away two points", 0)]),
    ("an anchor over a held course", ("road",), [("steer SE by S", 45), ("steer W by N", 30),
                                                 ("let go the anchor", 0)]),
    ("heave to over a held course", ("road",), [("steer SE by S", 45), ("steer W by N", 30),
                                                ("heave to", 0)]),
    ("the schooner, a wear by name", ("starboard", "topsail-schooner"),
     [("steer NE", 45), ("wear ship", 45), ("steer SE by S", 0)]),
    ("the lugger, a wear by name", ("starboard", "lugger"),
     [("steer NE", 45), ("wear ship", 45), ("steer SE by S", 0)]),
    ("left of the seven: NE, NW", ("larboard",), [("steer NE", 120), ("steer NW", 0)]),
    ("left of the seven: NE, W by N", ("larboard",), [("steer NE", 120), ("steer W by N", 0)]),
    ("left of the seven: NE, SW", ("larboard",), [("steer NE", 120), ("steer SW", 0)]),
    ("648", ("road",), [("steer W by N", 120), ("steer S by E", 120), ("steer NW", 0)]),
]
for name, sc, orders in G:
    if len(sys.argv) > 1 and sys.argv[1] not in name:
        continue
    show(name, give(scene(*sc, aweigh=240 if sc[0] == "road" else 0), orders))
