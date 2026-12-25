"""An observer (changes nothing): every asking of Ports.find whose answer is not the old rule's, and every voyage of the
business's own that was read by any words but the port's own names, or not read at all (carried fault 341)."""
import collections
import freesail.world.ports as PO, freesail.world.captains as K
DIFF = collections.Counter(); PASSED = collections.Counter(); ASKED = [0, 0]
_find = PO.Ports.find; _first = K.first_read
def old(self, words):
    key = " ".join(str(words).lower().split()).removeprefix("the ")
    for port in self.ports.values():
        if key in (port.id, port.name.lower()): return port
    return None
def find(self, words):
    r = _find(self, words); ASKED[0] += 1; o = old(self, words)
    if r is not o: DIFF[f"{words!r}: {o.id if o else None} -> {r.id if r else None}"] += 1
    return r
def first(world, said, destination="", origin=""):
    said = list(said); w, why = _first(world, said, destination, origin); ASKED[1] += 1
    if w != said[0]: PASSED[f"{said[0]!r} -> {w!r} ({why})"] += 1
    return w, why
PO.Ports.find = find; K.first_read = first
def table(): return {"asked": ASKED, "diff": dict(DIFF), "passed": dict(PASSED)}
